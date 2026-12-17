package com.nagraksha.firstaid.content

import android.content.Context
import com.google.gson.Gson
import com.google.gson.annotations.SerializedName
import com.nagraksha.firstaid.R

data class MythBusterContent(
    val version: String,
    val lastReviewed: String,
    val reviewedBy: String,
    val source: String,
    val myths: List<Myth>
) {
    data class Myth(
        val id: Int,
        val myth: String,
        val fact: String,
        @SerializedName("protocolRef") val protocolRef: String
    )

    companion object {
        private const val RESOURCE_ID = R.raw.myth_busters
        private val gson = Gson()

        fun load(context: Context): MythBusterContent {
            val inputStream = context.resources.openRawResource(RESOURCE_ID)
            val json = inputStream.readText()
            return gson.fromJson(json, MythBusterContent::class.java)
        }
    }
}