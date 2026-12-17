package com.nagraksha.firstaid.ml

import android.content.Context
import android.graphics.Bitmap
import android.util.Log
import org.tensorflow.lite.DataType
import org.tensorflow.lite.Interpreter
import org.tensorflow.lite.support.common.FileUtil
import org.tensorflow.lite.support.common.TensorOperator
import org.tensorflow.lite.support.common.TensorProcessor
import org.tensorflow.lite.support.common.ops.NormalizeOp
import org.tensorflow.lite.support.image.ImageProcessor
import org.tensorflow.lite.support.image.TensorImage
import org.tensorflow.lite.support.image.ops.ResizeOp
import org.tensorflow.lite.support.image.ops.ResizeWithCropOrPadOp
import org.tensorflow.lite.support.image.ops.Rot90Op
import org.tensorflow.lite.support.label.TensorLabel
import org.tensorflow.lite.support.tensorbuffer.TensorBuffer
import java.io.IOException
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.*
import kotlin.math.exp

/**
 * On-device snake classifier using TensorFlow Lite.
 * Loads model from assets, runs inference, applies temperature scaling.
 */
class SnakeClassifier(private val context: Context) {
    private val TAG = "SnakeClassifier"
    private var interpreter: Interpreter? = null
    private val labels = arrayOf(
        "cobra_type", "krait_type", "russells_viper",
        "saw_scaled_viper", "pit_viper", "other_venomous", "not_a_snake"
    )
    
    // Temperature scaling parameter (calibrated on validation set)
    private var temperature: Float = 1.0f
    
    // Reject threshold - if max prob < this, return "unsure"
    private var rejectThreshold: Float = 0.5f
    
    // Input/output specs
    private val inputSize = 224
    private val numClasses = 7
    
    companion object {
        const val MODEL_FILE = "model_fp32.tflite"
        const val MODEL_FILE_FP16 = "model_fp16.tflite"
    }
    
    /**
     * Initialize classifier - call once on background thread.
     */
    fun initialize(useFP16: Boolean = false): Boolean {
        return try {
            val modelFile = if (useFP16) MODEL_FILE_FP16 else MODEL_FILE
            val modelBuffer = FileUtil.loadMappedFile(context, modelFile)
            interpreter = Interpreter(modelBuffer)
            
            // Load temperature and threshold from model metadata or config
            loadCalibrationParams()
            
            Log.i(TAG, "TFLite interpreter initialized: $modelFile")
            Log.i(TAG, "Temperature: $temperature, Reject threshold: $rejectThreshold")
            true
        } catch (e: IOException) {
            Log.e(TAG, "Failed to load model", e)
            false
        }
    }
    
    private fun loadCalibrationParams() {
        // In production, load from model metadata or companion JSON
        // For now, use defaults calibrated during training
        temperature = 1.2f  // Example calibrated value
        rejectThreshold = 0.45f
    }
    
    /**
     * Classify a bitmap image.
     * Returns ClassifierResult with label, confidence, and all scores.
     */
    fun classify(bitmap: Bitmap): ClassifierResult {
        val startTime = System.currentTimeMillis()
        
        // Preprocess
        val inputTensor = preprocessBitmap(bitmap)
        
        // Run inference
        val outputBuffer = TensorBuffer.createFixedSize(intArrayOf(1, numClasses), DataType.FLOAT32)
        interpreter?.run(inputTensor.buffer, outputBuffer.buffer)
        
        // Postprocess
        val logits = outputBuffer.floatArray
        val probs = softmaxWithTemperature(logits)
        val maxIdx = probs.indices.maxByOrNull { probs[it] } ?: 0
        val maxProb = probs[maxIdx]
        
        // Apply reject threshold
        val finalLabel = if (maxProb >= rejectThreshold) {
            labels[maxIdx]
        } else {
            "unsure"
        }
        
        val isVenomous = finalLabel != "not_a_snake" && finalLabel != "unsure"
        
        val allScores = mutableMapOf<String, Float>()
        for (i in labels.indices) {
            allScores[labels[i]] = probs[i]
        }
        
        val inferenceTime = System.currentTimeMillis() - startTime
        Log.d(TAG, String.format("Inference: %dms, Label: %s, Conf: %.3f", 
            inferenceTime, finalLabel, maxProb))
        
        return ClassifierResult(
            label = finalLabel,
            confidence = maxProb,
            isVenomous = isVenomous,
            allScores = allScores,
            inferenceTimeMs = inferenceTime
        )
    }
    
    /**
     * Preprocess bitmap to model input format (CHW, normalized).
     */
    private fun preprocessBitmap(bitmap: Bitmap): TensorImage {
        // Convert to TensorImage with preprocessing
        val imageProcessor = ImageProcessor.Builder()
            .add(ResizeWithCropOrPadOp(inputSize, inputSize))
            .add(ResizeOp(inputSize, inputSize, ResizeOp.ResizeMethod.BILINEAR))
            .add(NormalizeOp(0.485f, 0.229f))  // Mean, std for R
            .add(NormalizeOp(0.456f, 0.224f))  // Mean, std for G
            .add(NormalizeOp(0.406f, 0.225f))  // Mean, std for B
            .build()
        
        val tensorImage = TensorImage.fromBitmap(bitmap)
        return imageProcessor.process(tensorImage)
    }
    
    /**
     * Softmax with temperature scaling.
     */
    private fun softmaxWithTemperature(logits: FloatArray): FloatArray {
        val scaled = logits.map { it / temperature }.toFloatArray()
        val maxLogit = scaled.maxOrNull() ?: 0f
        val expSum = scaled.map { exp((it - maxLogit).toDouble()) }.sum()
        return scaled.map { (exp((it - maxLogit).toDouble()) / expSum).toFloat() }.toFloatArray()
    }
    
    /**
     * Release resources.
     */
    fun close() {
        interpreter?.close()
        interpreter = null
    }
}

/**
 * Result from on-device classifier.
 */
data class ClassifierResult(
    val label: String,
    val confidence: Float,
    val isVenomous: Boolean,
    val allScores: Map<String, Float>,
    val inferenceTimeMs: Long = 0
) {
    val displayName: String
        get() = when (label) {
            "cobra_type" -> "Cobra-type"
            "krait_type" -> "Krait-type"
            "russells_viper" -> "Russell's Viper"
            "saw_scaled_viper" -> "Saw-scaled Viper"
            "pit_viper" -> "Pit Viper"
            "other_venomous" -> "Other Venomous"
            "not_a_snake" -> "Not a Snake"
            "unsure" -> "Uncertain"
            else -> label
        }
    
    val safetyBadge: String
        get() = when {
            label == "unsure" -> "? Uncertain - seek medical help"
            isVenomous -> "⚠ VENOMOUS GROUP"
            else -> "✓ Not a snake"
        }
}