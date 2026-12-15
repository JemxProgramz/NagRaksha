package com.nagraksha.firstaid

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.spacer
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.Checkbox
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Warning
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.res.colorResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.nagraksha.firstaid.model.HandoverData
import com.nagraksha.firstaid.model.Symptom
import com.nagraksha.firstaid.ui.theme.NagRakshaTheme
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

@OptIn(ExperimentalMaterial3Api::class)
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            NagRakshaTheme {
                EmergencyScreen()
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EmergencyScreen() {
    val handover by remember { mutableStateOf(HandoverData.empty()) }
    val scrollState = rememberScrollState()

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(scrollState)
            .padding(16.dp)
    ) {
        // Emergency header - always visible, high contrast
        EmergencyHeader()

        // Call 108 button - LARGE, never blocked
        CallEmergencyButton()

        // First aid steps
        FirstAidSteps()

        // Handover card (bite time + symptoms)
        HandoverCard(handover = handover, onUpdate = { handover = it })

        // Safety warning
        SafetyWarning()
    }
}

@Composable
fun EmergencyHeader() {
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.primary,
            contentColor = MaterialTheme.colorScheme.onPrimary
        ),
        elevation = 4.dp
    ) {
        Text(
            text = stringResource(R.string.emergency_title),
            fontSize = 28.sp,
            fontWeight = FontWeight.Bold,
            textAlign = TextAlign.Center,
            modifier = Modifier.padding(24.dp)
        )
    }
}

@Composable
fun CallEmergencyButton() {
    Button(
        onClick = { context ->
            val intent = Intent(Intent.ACTION_CALL).apply {
                data = Uri.parse("tel:108")
                flags = Intent.FLAG_ACTIVITY_NEW_TASK
            }
            if (context.checkSelfPermission(android.Manifest.permission.CALL_PHONE) ==
                android.content.pm.PackageManager.PERMISSION_GRANTED) {
                context.startActivity(intent)
            } else {
                // Fallback to dialer (no permission needed)
                val dialIntent = Intent(Intent.ACTION_DIAL).apply {
                    data = Uri.parse("tel:108")
                    flags = Intent.FLAG_ACTIVITY_NEW_TASK
                }
                context.startActivity(dialIntent)
            }
        },
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 16.dp)
            .height(80.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = MaterialTheme.colorScheme.error,
            contentColor = MaterialTheme.colorScheme.onError
        ),
        shape = MaterialTheme.shapes.cornerExtraLarge
    ) {
        Row(
            modifier = Modifier.fillMaxSize(),
            horizontalArrangement = Arrangement.Center,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Icon(
                imageVector = Icons.Filled.Call,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.onError,
                modifier = Modifier.size(32.dp)
            )
            spacer(horizontal = 12.dp)
            Text(
                text = stringResource(R.string.call_108),
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold
            )
        }
    }
}

@Composable
fun FirstAidSteps() {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 8.dp),
        elevation = 2.dp
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(
                text = stringResource(R.string.first_aid_title),
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.primary
            )
            spacer(vertical = 12.dp)
            FirstAidStep(1, R.string.first_aid_step_1)
            FirstAidStep(2, R.string.first_aid_step_2)
            FirstAidStep(3, R.string.first_aid_step_3)
            FirstAidStep(4, R.string.first_aid_step_4)
            FirstAidStep(5, R.string.first_aid_step_5)
            FirstAidStep(6, R.string.first_aid_step_6)
            FirstAidStep(7, R.string.first_aid_step_7)
        }
    }
}

@Composable
fun FirstAidStep(number: Int, stringRes: Int) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 8.dp),
        verticalAlignment = Alignment.Top
    ) {
        Text(
            text = "$number.",
            fontSize = 16.sp,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.primary,
            modifier = Modifier.padding(end = 12.dp, top = 2.dp)
        )
        Text(
            text = stringResource(stringRes),
            fontSize = 16.sp,
            lineHeight = 24.sp,
            modifier = Modifier.weight(1f)
        )
    }
}

@Composable
fun HandoverCard(handover: HandoverData, onUpdate: (HandoverData) -> Unit) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 8.dp),
        elevation = 2.dp
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            // Title row with clear button
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = stringResource(R.string.handover_title),
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary
                )
                IconButton(onClick = { showClearConfirm(onUpdate) }) {
                    Icon(
                        imageVector = Icons.Filled.Delete,
                        contentDescription = stringResource(R.string.clear_case),
                        tint = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
            spacer(vertical = 12.dp)

            // Bite time
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = stringResource(R.string.bite_time_label),
                    fontSize = 16.sp,
                    fontWeight = FontWeight.Medium,
                    modifier = Modifier.padding(end = 12.dp)
                )
                Text(
                    text = handover.formattedBiteTime(),
                    fontSize = 18.sp,
                    fontWeight = FontWeight.Bold,
                    color = if (handover.hasUrgentSymptoms()) MaterialTheme.colorScheme.error
                    else MaterialTheme.colorScheme.onSurface
                )
            }
            spacer(vertical = 16.dp)

            // Symptoms checklist
            Text(
                text = stringResource(R.string.symptoms_label),
                fontSize = 16.sp,
                fontWeight = FontWeight.Medium
            )
            spacer(vertical = 8.dp)
            SymptomChecklist(
                selectedSymptoms = handover.symptoms,
                onChange = { newSymptoms ->
                    onUpdate(handover.copy(symptoms = newSymptoms))
                }
            )
            spacer(vertical = 16.dp)

            // Photo + model guess placeholder
            HandoverPhotoSection(handover = handover, onUpdate = onUpdate)
        }
    }
}

@Composable
fun SymptomChecklist(selectedSymptoms: Set<Symptom>, onChange: (Set<Symptom>) -> Unit) {
    Column {
        Symptom.values().forEach { symptom ->
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 8.dp)
                    .height(48.dp), // Minimum touch target
                verticalAlignment = Alignment.CenterVertically
            ) {
                Checkbox(
                    checked = symptom in selectedSymptoms,
                    onCheckedChange = { checked ->
                        onChange(if (checked) selectedSymptoms + symptom else selectedSymptoms - symptom)
                    },
                    colors = androidx.compose.material3.CheckboxDefaults.colors(
                        checkedColor = MaterialTheme.colorScheme.primary,
                        uncheckedColor = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                )
                spacer(horizontal = 12.dp)
                Text(
                    text = stringResource(symptom.labelRes),
                    fontSize = 16.sp,
                    modifier = Modifier.weight(1f)
                )
                if (symptom in setOf(
                    Symptom.DROOPING_EYELIDS,
                    Symptom.BLEEDING,
                    Symptom.TROUBLE_BREATHING,
                    Symptom.SPREADING_SWELLING
                )) {
                    Icon(
                        imageVector = Icons.Filled.Warning,
                        contentDescription = "Urgent symptom",
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(20.dp)
                    )
                }
            }
        }
    }
}

@Composable
fun HandoverPhotoSection(handover: HandoverData, onUpdate: (HandoverData) -> Unit) {
    Column {
        Text(
            text = stringResource(R.string.photo_label),
            fontSize = 16.sp,
            fontWeight = FontWeight.Medium
        )
        spacer(vertical = 8.dp)

        // Photo placeholder - will wire to camera/gallery in Week 3
        androidx.compose.foundation.Card(
            modifier = Modifier
                .fillMaxWidth()
                .height(200.dp)
                .padding(vertical = 8.dp),
            colors = androidx.compose.material3.CardDefaults.cardColors(
                containerColor = MaterialTheme.colorScheme.surfaceContainerHighest
            )
        ) {
            androidx.compose.foundation.layout.Box(
                modifier = Modifier.fillMaxSize(),
                contentAlignment = androidx.compose.ui.Alignment.Center
            ) {
                Text(
                    text = "Photo placeholder\n(Camera/Gallery in Week 3)",
                    textAlign = TextAlign.Center,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    fontSize = 16.sp
                )
            }
        }

        // Model guess placeholder
        if (handover.modelGuess != null) {
            spacer(vertical = 12.dp)
            Row {
                Text(
                    text = stringResource(R.string.model_guess_label),
                    fontSize = 16.sp,
                    fontWeight = FontWeight.Medium,
                    modifier = Modifier.padding(end = 12.dp)
                )
                Text(
                    text = "${handover.modelGuess} (${(handover.modelConfidence * 100).toInt()}%)",
                    fontSize = 16.sp,
                    color = MaterialTheme.colorScheme.primary
                )
            }
        }
    }
}

@Composable
fun showClearConfirm(onUpdate: (HandoverData) -> Unit) {
    // In a real implementation, this would show a dialog
    // For now, just clear directly with a visual cue
    onUpdate(HandoverData.empty())
}

@Composable
fun SafetyWarning() {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 16.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.secondaryContainer,
            contentColor = MaterialTheme.colorScheme.onSecondaryContainer
        ),
        elevation = 1.dp
    ) {
        Row(
            modifier = Modifier.padding(16.dp),
            verticalAlignment = Alignment.Top
        ) {
            Icon(
                imageVector = Icons.Filled.Warning,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.secondary,
                modifier = Modifier.size(24.dp).padding(top = 2.dp)
            )
            spacer(horizontal = 12.dp)
            Text(
                text = stringResource(R.string.safety_warning),
                fontSize = 14.sp,
                modifier = Modifier.weight(1f)
            )
        }
    }
}

// Edge-to-edge support
@Composable
fun ComponentActivity.enableEdgeToEdge() {
    // Window compat handled by Activity
}