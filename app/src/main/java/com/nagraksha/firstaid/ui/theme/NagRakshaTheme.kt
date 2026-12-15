package com.nagraksha.firstaid.ui.theme

import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.colorResource
import com.nagraksha.firstaid.R

@Composable
fun NagRakshaTheme(content: @Composable () -> Unit) {
    val red = colorResource(R.color.emergency_red)
    val redContainer = colorResource(R.color.emergency_red_container)
    val white = colorResource(R.color.white)
    val black = colorResource(R.color.black)
    val colorScheme = lightColorScheme(
        primary = red,
        onPrimary = white,
        primaryContainer = redContainer,
        onPrimaryContainer = black,
        secondary = colorResource(R.color.emergency_orange),
        onSecondary = white,
        secondaryContainer = colorResource(R.color.emergency_orange_container),
        onSecondaryContainer = black,
        error = red,
        onError = white,
        errorContainer = redContainer,
        onErrorContainer = black,
        surface = white,
        onSurface = black
    )
    MaterialTheme(colorScheme = colorScheme) {
        Surface(modifier = Modifier.fillMaxSize(), content = content)
    }
}
