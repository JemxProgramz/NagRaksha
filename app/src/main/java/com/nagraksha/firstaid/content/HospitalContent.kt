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
    private val gson = Gson()

    fun load(context: Context): HospitalList =
        context.resources.openRawResource(R.raw.hospitals).bufferedReader().use {
            gson.fromJson(it, HospitalList::class.java)
        }
}
