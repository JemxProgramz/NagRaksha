package com.nagraksha.firstaid

import android.app.Application

class NagRakshaApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        // No heavy initialization - emergency screen must be instant
    }
}