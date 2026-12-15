package com.nagraksha.firstaid.content

import android.content.Context
import com.google.gson.Gson
import com.google.gson.annotations.SerializedName
import com.nagraksha.firstaid.R

/**
 * First-aid content loaded from JSON resource.
 * Clinical sign-off required before release - see first_aid_content.json for reviewer field.
 */
data class FirstAidContent(
    val version: String,
    val lastReviewed: String,
    val reviewedBy: String,
    val protocolSource: String,
    val steps: List<FirstAidStep>,
    val urgentSymptoms: List<String>,
    val doNotList: List<String>
) {
    data class FirstAidStep(
        val id: Int,
        val order: Int,
        @SerializedName("text") val text: String,
        @SerializedName("protocolRef") val protocolRef: String
    )

    companion object {
        private val gson = Gson()

        fun load(context: Context): FirstAidContent {
            return context.resources.openRawResource(R.raw.first_aid_content).bufferedReader().use {
                gson.fromJson(it, FirstAidContent::class.java)
            }
        }
    }
}
