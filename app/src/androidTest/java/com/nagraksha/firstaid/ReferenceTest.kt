package com.nagraksha.firstaid

import android.graphics.BitmapFactory
import android.util.Base64
import androidx.test.platform.app.InstrumentationRegistry
import com.google.gson.Gson
import com.nagraksha.firstaid.ml.SnakeClassifier
import org.junit.Test
import java.io.File

class ReferenceTest {
    private data class Input(val index: Int, val png: String)

    @Test fun compareReferencePhotos() {
        val cache = InstrumentationRegistry.getInstrumentation().targetContext.cacheDir
        val gson = Gson()
        val model = InstrumentationRegistry.getArguments().getString("model")
        require(model == "model_fp32.tflite" || model == "model_fp16.tflite")
        val inputs = File(cache, "inputs.json")
        try {
            SnakeClassifier(File(cache, model!!), File(cache, "model_card.json")).use { classifier ->
                val rows = inputs.reader().use { gson.fromJson(it, Array<Input>::class.java) }
                val results = rows.map { row ->
                    val bytes = Base64.decode(row.png, Base64.DEFAULT)
                    val bitmap = requireNotNull(BitmapFactory.decodeByteArray(bytes, 0, bytes.size))
                    val output = try { classifier.logits(bitmap) } finally { bitmap.recycle() }
                    mapOf("index" to row.index, "output" to output,
                        "predicted_class" to output.indices.maxBy { output[it] },
                        "confidence" to SnakeClassifier.confidence(output, 1f))
                }
                File(cache, "outputs.json").writeText(gson.toJson(results))
            }
        } finally {
            inputs.delete()
        }
    }
}
