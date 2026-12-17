package com.nagraksha.firstaid.util

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.content.ContentResolver
import android.util.Log
import kotlin.math.max

/**
 * Blur detection using Laplacian variance.
 * Thresholds calibrated from quality_gate.py calibration.
 * 
 * Returns variance * 1000 as integer for easy comparison.
 */
object BlurDetector {
    private const val TAG = "BlurDetector"
    
    // Thresholds (Laplacian variance * 1000)
    // Low: retake recommended, High: good quality
    // These are provisional - calibrate with quality_gate.py on real photos
    const val BLUR_THRESHOLD_LOW = 50_000   // ~50 variance - retake
    const val BLUR_THRESHOLD_HIGH = 100_000 // ~100 variance - good
    
    enum class BlurResult {
        GOOD,           // Above HIGH threshold
        ACCEPTABLE,     // Between LOW and HIGH
        BLURRY,         // Below LOW threshold - retake
        ERROR           // Could not process
    }
    
    data class BlurAnalysis(
        val result: BlurResult,
        val variance: Long,  // Laplacian variance * 1000
        val message: String
    )
    
    /**
     * Analyze blur from a Bitmap.
     */
    fun analyze(bitmap: Bitmap): BlurAnalysis {
        if (bitmap.width == 0 || bitmap.height == 0) {
            return BlurAnalysis(BlurResult.ERROR, 0, "Invalid bitmap")
        }
        
        // Downsample for faster processing (max 512px)
        val scale = minOf(1f, 512f / max(bitmap.width, bitmap.height))
        val scaledBitmap = if (scale < 1.0f) {
            Bitmap.createScaledBitmap(bitmap, 
                (bitmap.width * scale).toInt().coerceAtLeast(1),
                (bitmap.height * scale).toInt().coerceAtLeast(1),
                true)
        } else {
            bitmap
        }
        
        // Convert to grayscale
        val grayBitmap = Bitmap.createBitmap(scaledBitmap.width, scaledBitmap.height, Bitmap.Config.ARGB_8888)
        val canvas = android.graphics.Canvas(grayBitmap)
        val paint = android.graphics.Paint()
        val colorMatrix = android.graphics.ColorMatrix().apply { setSaturation(0f) }
        paint.colorFilter = android.graphics.ColorMatrixColorFilter(colorMatrix)
        canvas.drawBitmap(scaledBitmap, 0f, 0f, paint)
        
        // Compute Laplacian using convolution
        val variance = computeLaplacianVariance(grayBitmap)
        val varianceScaled = (variance * 1000).toLong()
        
        val result = when {
            varianceScaled >= BLUR_THRESHOLD_HIGH -> BlurResult.GOOD
            varianceScaled >= BLUR_THRESHOLD_LOW -> BlurResult.ACCEPTABLE
            else -> BlurResult.BLURRY
        }
        
        val message = when (result) {
            BlurResult.GOOD -> "Photo is clear"
            BlurResult.ACCEPTABLE -> "Photo is acceptable"
            BlurResult.BLURRY -> "Photo is blurry - retake recommended"
            BlurResult.ERROR -> "Could not analyze photo"
        }
        
        if (scaledBitmap != bitmap) scaledBitmap.recycle()
        grayBitmap.recycle()
        
        return BlurAnalysis(result, varianceScaled, message)
    }
    
    /**
     * Analyze blur from a Uri (loads bitmap internally).
     */
    fun analyze(contentResolver: ContentResolver, uri: Uri): BlurAnalysis {
        return try {
            val bitmap = decodePhoto(contentResolver, uri)
                ?: return BlurAnalysis(BlurResult.ERROR, 0, "Could not decode image")
            try { analyze(bitmap) } finally { bitmap.recycle() }
        } catch (e: Exception) {
            Log.e(TAG, "Error analyzing blur", e)
            BlurAnalysis(BlurResult.ERROR, 0, "Error: ${e.message}")
        }
    }

    internal fun decodePhoto(contentResolver: ContentResolver, uri: Uri): Bitmap? {
        val options = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, options) }
        if (options.outWidth <= 0 || options.outHeight <= 0) return null
        options.inSampleSize = 1
        while (max(options.outWidth, options.outHeight) / options.inSampleSize > 1024) {
            options.inSampleSize *= 2
        }
        options.inJustDecodeBounds = false
        return contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, options) }
    }
    
    /**
     * Compute Laplacian variance using 3x3 kernel.
     * Kernel: [[0, 1, 0], [1, -4, 1], [0, 1, 0]]
     */
    private fun computeLaplacianVariance(bitmap: Bitmap): Double {
        val width = bitmap.width
        val height = bitmap.height
        
        // Get pixels as int array (ARGB)
        val pixels = IntArray(width * height)
        bitmap.getPixels(pixels, 0, width, 0, 0, width, height)
        
        // Convert to grayscale double array
        val gray = DoubleArray(width * height)
        for (i in pixels.indices) {
            val p = pixels[i]
            val r = (p shr 16) and 0xFF
            val g = (p shr 8) and 0xFF
            val b = p and 0xFF
            // Standard luminance
            gray[i] = (0.299 * r + 0.587 * g + 0.114 * b)
        }
        
        // Apply Laplacian kernel (3x3)
        // [[0, 1, 0], [1, -4, 1], [0, 1, 0]]
        val laplacian = DoubleArray(width * height)
        
        for (y in 1 until height - 1) {
            for (x in 1 until width - 1) {
                val idx = y * width + x
                val sum = gray[idx - width] +     // top
                          gray[idx - 1] +         // left
                          gray[idx + 1] +         // right
                          gray[idx + width] -     // bottom
                          4.0 * gray[idx]         // center * -4
                laplacian[idx] = sum
            }
        }
        
        // Compute variance of Laplacian (excluding borders)
        var sum = 0.0
        var sumSq = 0.0
        var count = 0
        
        for (y in 1 until height - 1) {
            for (x in 1 until width - 1) {
                val v = laplacian[y * width + x]
                sum += v
                sumSq += v * v
                count++
            }
        }
        
        if (count == 0) return 0.0
        
        val mean = sum / count
        val variance = (sumSq / count) - (mean * mean)
        return max(0.0, variance)
    }
}
