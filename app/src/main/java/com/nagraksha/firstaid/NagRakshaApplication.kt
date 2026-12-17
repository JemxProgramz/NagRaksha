package com.nagraksha.firstaid

import android.app.Application
import java.io.File

class NagRakshaApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        // No heavy initialization - emergency screen must be instant
        File(cacheDir, "case-photos").listFiles()?.forEach { it.delete() }
    }
}
