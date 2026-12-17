package com.nagraksha.firstaid.ml

import android.graphics.Bitmap
import com.google.gson.Gson
import org.tensorflow.lite.DataType
import org.tensorflow.lite.Interpreter
import java.io.Closeable
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.MessageDigest
import kotlin.math.exp

/** Debug-only inference for reference comparisons. Never runs in the handover flow. */
class SnakeClassifier(model: File, card: File) : Closeable {
    private data class Calibration(val temperature: Float, val reject_threshold: Float, val group_labels: List<String>)
    private data class Card(val sha256: Map<String, String>, val calibration: Calibration?, val output_classes: List<String>)

    private val metadata = card.reader().use { Gson().fromJson(it, Card::class.java) }
    private val interpreter: Interpreter

    init {
        val bytes = model.readBytes()
        val hash = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
        require(metadata.sha256[model.name] == hash && metadata.output_classes == labels)
        metadata.calibration?.let {
            require(it.group_labels == labels && it.temperature.isFinite() && it.temperature > 0 &&
                it.reject_threshold in 0f..1f)
        }
        val buffer = ByteBuffer.allocateDirect(bytes.size).order(ByteOrder.nativeOrder())
        buffer.put(bytes).rewind()
        interpreter = Interpreter(buffer)
        val input = interpreter.getInputTensor(0)
        val output = interpreter.getOutputTensor(0)
        if (input.dataType() != DataType.FLOAT32 || output.dataType() != DataType.FLOAT32 ||
            !input.shape().contentEquals(intArrayOf(1, 224, 224, 3)) ||
            !output.shape().contentEquals(intArrayOf(1, labels.size))) {
            close()
            error("Unexpected classifier input or output")
        }
    }

    fun logits(bitmap: Bitmap): FloatArray {
        val scaled = Bitmap.createScaledBitmap(bitmap, 224, 224, true)
        val pixels = IntArray(224 * 224)
        scaled.getPixels(pixels, 0, 224, 0, 0, 224, 224)
        if (scaled !== bitmap) scaled.recycle()
        val input = ByteBuffer.allocateDirect(pixels.size * 12).order(ByteOrder.nativeOrder())
        input.asFloatBuffer().put(normalize(pixels))
        val result = arrayOf(FloatArray(labels.size))
        interpreter.run(input, result)
        return result.single().also { require(it.all(Float::isFinite)) }
    }

    fun classify(logits: FloatArray): String {
        val calibration = requireNotNull(metadata.calibration) { "Calibration required" }
        return decide(logits, calibration.temperature, calibration.reject_threshold)
    }

    override fun close() = interpreter.close()

    companion object {
        private val labels = listOf("cobra_type", "krait_type", "russells_viper", "saw_scaled_viper",
            "pit_viper", "other_venomous", "not_a_snake")

        internal fun normalize(pixels: IntArray): FloatArray {
            val means = floatArrayOf(.485f, .456f, .406f)
            val std = floatArrayOf(.229f, .224f, .225f)
            return FloatArray(pixels.size * 3) { index ->
                val channel = index % 3
                val value = (pixels[index / 3] ushr (16 - channel * 8)) and 255
                (value / 255f - means[channel]) / std[channel]
            }
        }

        fun confidence(logits: FloatArray, temperature: Float): Double {
            require(logits.size == labels.size && logits.all(Float::isFinite))
            val max = logits.max().toDouble()
            return 1.0 / logits.sumOf { exp((it - max) / temperature) }
        }

        internal fun decide(logits: FloatArray, temperature: Float, threshold: Float): String =
            if (confidence(logits, temperature) < threshold) "unsure"
            else labels[logits.indices.maxBy { logits[it] }]
    }
}
