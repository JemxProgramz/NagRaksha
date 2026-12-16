package com.nagraksha.firstaid.content

import android.content.Context
import com.google.gson.Gson
import com.nagraksha.firstaid.R
import com.nagraksha.firstaid.model.HospitalList

/**
 * Hospital data loaded from JSON resource.
 * Only phone-verified entries are included in the app.
 */
object HospitalContent {
    private const val RESOURCE_ID = R.raw.hospitals
    private val gson = Gson()

    fun load(context: Context): HospitalList {
        val inputStream = context.resources.openRawResource(RESOURCE_ID)
        val json = inputStream.readText()
        return gson.fromJson(json, HospitalList::class.java)
    }
}