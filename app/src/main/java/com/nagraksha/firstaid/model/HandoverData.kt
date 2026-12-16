package com.nagraksha.firstaid.model

import android.net.Uri
import com.nagraksha.firstaid.R
import java.io.Serializable
import java.util.concurrent.TimeUnit

/**
 * Holds the current emergency case data in memory only.
 * No persistence - cleared when user taps "Clear case" or app restarts.
 */
data class HandoverData(
    val biteTimeMillis: Long? = null,
    val symptoms: Set<Symptom> = emptySet(),
    val snakePhotoUri: Uri? = null,
    val modelGuess: String? = null,
    val modelConfidence: Float = 0f
) : Serializable {

    fun formattedBiteTime(): String {
        val diff = System.currentTimeMillis() - (biteTimeMillis ?: return "Unknown")
        val minutes = TimeUnit.MILLISECONDS.toMinutes(diff)
        val hours = TimeUnit.MILLISECONDS.toHours(diff)
        return if (hours > 0) "${hours}h ${minutes % 60}m ago"
        else if (minutes > 0) "${minutes}m ago"
        else "Just now"
    }

    fun hasUrgentSymptoms(): Boolean {
        return symptoms.any { it.urgent }
    }

    companion object {
        fun empty(): HandoverData = HandoverData()
    }
}

enum class Symptom(
    val labelRes: Int,
    val urgent: Boolean = false
) {
    DROOPING_EYELIDS(R.string.symptom_drooping_eyelids, urgent = true),
    BLEEDING(R.string.symptom_bleeding, urgent = true),
    TROUBLE_BREATHING(R.string.symptom_trouble_breathing, urgent = true),
    SPREADING_SWELLING(R.string.symptom_spreading_swelling, urgent = true),
    NAUSEA(R.string.symptom_nausea),
    BLURRED_VISION(R.string.symptom_blurred_vision)
}
