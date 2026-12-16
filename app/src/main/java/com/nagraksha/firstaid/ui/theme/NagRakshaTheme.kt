package com.nagraksha.firstaid.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.colorResource
import com.nagraksha.firstaid.R

private val palette = lightColorScheme(
    primary = Color(0xFF00695B),
    onPrimary = Color.White,
    primaryContainer = Color(0xFFDAF3EA),
    onPrimaryContainer = Color(0xFF073F39),
    background = Color(0xFFF5F8F7),
    surface = Color.White,
    onSurfaceVariant = Color(0xFF455D59),
    outline = Color(0xFF657972),
    onError = Color.White,
    errorContainer = Color(0xFFFFE9E7)
)

@Composable
fun NagRakshaTheme(content: @Composable () -> Unit) {
    val ink = colorResource(R.color.text_primary)
    val colors = palette.copy(
        onBackground = ink,
        onSurface = ink,
        outlineVariant = colorResource(R.color.divider),
        error = colorResource(R.color.emergency_red)
    )
    MaterialTheme(colorScheme = colors, content = content)
}
