package com.nagraksha.firstaid.ui

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.nagraksha.firstaid.R
import com.nagraksha.firstaid.content.FirstAidContent

@Composable
internal fun Page(content: @Composable ColumnScope.() -> Unit) {
    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
        content = content
    )
}

@Composable
internal fun Banner(title: String, subtitle: String, illustration: Int) {
    val colors = MaterialTheme.colorScheme
    BoxWithConstraints(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(24.dp)).background(colors.primaryContainer)
    ) {
        val showArt = maxWidth >= 312.dp * LocalDensity.current.fontScale
        val titleSize = if (maxWidth < 340.dp) 26.sp else 29.sp
        if (showArt) {
            Box(Modifier.align(Alignment.BottomEnd).width((maxWidth * 0.48f).coerceAtMost(200.dp))) {
                Image(painterResource(illustration), null, Modifier.fillMaxWidth(), alignment = Alignment.BottomEnd)
                Box(Modifier.matchParentSize().background(Brush.horizontalGradient(
                    0f to colors.primaryContainer, 0.13f to Color.Transparent
                )))
            }
        }
        Column(
            Modifier.width(if (showArt) maxWidth * 0.54f else maxWidth)
                .heightIn(min = 156.dp).padding(start = 18.dp, end = 6.dp, top = 18.dp, bottom = 18.dp),
            verticalArrangement = Arrangement.Center
        ) {
            Text(
                title, Modifier.semantics { heading() }, color = colors.onPrimaryContainer,
                fontSize = titleSize,
                fontWeight = FontWeight.Bold, lineHeight = 33.sp, letterSpacing = (-0.9).sp
            )
            Spacer(Modifier.height(10.dp))
            Text(subtitle, color = colors.onPrimaryContainer, style = MaterialTheme.typography.bodyMedium)
        }
    }
}

@Composable
internal fun SectionTitle(title: String, modifier: Modifier = Modifier) {
    Text(
        title, modifier.semantics { heading() }, fontSize = 21.sp, lineHeight = 27.sp,
        letterSpacing = (-0.4).sp, fontWeight = FontWeight.Bold
    )
}

@Composable
internal fun Panel(content: @Composable ColumnScope.() -> Unit) {
    Surface(shape = RoundedCornerShape(20.dp), modifier = Modifier.fillMaxWidth()) {
        Column(Modifier.padding(horizontal = 16.dp), content = content)
    }
}

@Composable
internal fun EmergencyScreen() {
    val context = LocalContext.current
    // First aid steps (loaded from content file)
    val guide = remember(context) { FirstAidContent.load(context) }
    Page {
        Banner(stringResource(R.string.emergency_title), guide.reviewedBy, R.drawable.ambulance)
        SectionTitle(stringResource(R.string.first_aid_title))
        Panel {
            guide.steps.forEachIndexed { index, step ->
                if (index > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                Row(
                    Modifier.padding(vertical = 16.dp),
                    horizontalArrangement = Arrangement.spacedBy(14.dp)
                ) {
                    Surface(shape = CircleShape, color = MaterialTheme.colorScheme.primary) {
                        Box(Modifier.sizeIn(minWidth = 32.dp, minHeight = 32.dp), contentAlignment = Alignment.Center) {
                            Text(step.order.toString(), fontWeight = FontWeight.Bold)
                        }
                    }
                    Text(
                        step.text, Modifier.weight(1f).padding(top = 3.dp),
                        fontSize = 17.sp, lineHeight = 25.sp, letterSpacing = 0.sp
                    )
                }
            }
        }
        // Safety warning
        Text(stringResource(R.string.safety_warning), color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
internal fun AboutScreen() {
    val context = LocalContext.current
    val guide = remember(context) { FirstAidContent.load(context) }
    Page {
        Banner(stringResource(R.string.about_title), stringResource(R.string.about_subtitle), R.drawable.ambulance)
        SectionTitle(stringResource(R.string.about_scope))
        Panel {
            Text(stringResource(R.string.about_text), Modifier.padding(vertical = 18.dp))
            HorizontalDivider()
            Text(stringResource(R.string.safety_warning), Modifier.padding(vertical = 18.dp))
        }
        SectionTitle(stringResource(R.string.about_details))
        Panel {
            Detail(stringResource(R.string.about_review), guide.reviewedBy)
            HorizontalDivider()
            Detail(stringResource(R.string.about_storage), stringResource(R.string.storage_note))
            HorizontalDivider()
            Detail(stringResource(R.string.about_version), com.nagraksha.firstaid.BuildConfig.VERSION_NAME)
        }
    }
}

@Composable
private fun Detail(name: String, value: String) {
    Column(Modifier.padding(vertical = 16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(name, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.labelLarge)
        Text(value, fontWeight = FontWeight.Medium)
    }
}
