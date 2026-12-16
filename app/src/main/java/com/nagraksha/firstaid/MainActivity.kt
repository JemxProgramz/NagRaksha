package com.nagraksha.firstaid

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.LocalHospital
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CheckboxDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.material3.rememberScaffoldState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavBackStackEntry
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.nagraksha.firstaid.content.FirstAidContent
import com.nagraksha.firstaid.model.HandoverData
import com.nagraksha.firstaid.model.Symptom
import com.nagraksha.firstaid.ui.HospitalScreen
import com.nagraksha.firstaid.ui.theme.NagRakshaTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            NagRakshaTheme {
                AppNavHost()
            }
        }
    }
}

@Composable
fun AppNavHost() {
    val navController = rememberNavController()
    val scaffoldState = rememberScaffoldState()

    androidx.compose.material3.Scaffold(
        scaffoldState = scaffoldState,
        bottomBar = { BottomNavBar(navController) }
    ) { innerPadding ->
        NavHost(navController, startDestination = "emergency", modifier = Modifier.padding(innerPadding)) {
            composable("emergency") {
                EmergencyScreen()
            }
            composable("hospitals") {
                HospitalScreen()
            }
            composable("about") {
                AboutScreen()
            }
        }
    }
}

@Composable
fun BottomNavBar(navController: androidx.navigation.NavController) {
    val items = listOf(
        BottomNavItem("emergency", R.string.nav_emergency, Icons.Filled.Warning),
        BottomNavItem("hospitals", R.string.nav_hospitals, Icons.Filled.LocalHospital),
        BottomNavItem("about", R.string.nav_about, Icons.Filled.Info)
    )

    NavigationBar {
        items.forEach { item ->
            val selected = navController.currentBackStackEntryAsState().value?.destination?.route == item.route
            NavigationBarItem(
                selected = selected,
                onClick = {
                    navController.navigate(item.route) {
                        popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                        launchSingleTop = true
                        restoreState = true
                    }
                },
                icon = { Icon(imageVector = item.icon, contentDescription = null) },
                label = { Text(text = stringResource(item.labelRes)) }
            )
        }
    }
}

data class BottomNavItem(
    val route: String,
    val labelRes: Int,
    val icon: androidx.compose.material.icons.Icons.Filled
)

@Composable
fun AboutScreen() {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        androidx.compose.material3.TopAppBar(
            title = { Text(text = stringResource(R.string.about_title)) },
            colors = androidx.compose.material3.TopAppBarDefaults.topAppBarColors(
                containerColor = androidx.compose.material3.MaterialTheme.colorScheme.primary,
                titleContentColor = androidx.compose.material3.MaterialTheme.colorScheme.onPrimary
            )
        )

        androidx.compose.material3.Card(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            elevation = androidx.compose.material3.CardDefaults.cardElevation(defaultElevation = 2.dp)
        ) {
            Column(modifier = Modifier.padding(16.dp)) {
                Text(
                    text = stringResource(R.string.about_text),
                    fontSize = 16.sp,
                    lineHeight = 24.sp
                )
                androidx.compose.foundation.layout.Spacer(Modifier.padding(vertical = 16.dp))
                Text(
                    text = stringResource(R.string.safety_warning),
                    fontSize = 14.sp,
                    fontWeight = FontWeight.Bold,
                    color = androidx.compose.material3.MaterialTheme.colorScheme.error
                )
                androidx.compose.foundation.layout.Spacer(Modifier.padding(vertical = 8.dp))
                Text(
                    text = "Version 1.0.0\nData: Indian National Snakebite Protocol\nModel: MobileNetV3-Small (on-device)\nDistrict: Tirunelveli, Tamil Nadu",
                    fontSize = 14.sp,
                    color = androidx.compose.material3.MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        }
    }
}

@Composable
fun androidx.navigation.NavController.currentBackStackEntryAsState(): androidx.compose.runtime.State<NavBackStackEntry?> {
    return this.getCurrentBackStackEntryAsState()
}

@Composable
fun EmergencyScreen() {
    var handover by remember { mutableStateOf(HandoverData.empty()) }
    val scrollState = rememberScrollState()
    val context = LocalContext.current
    val firstAidContent = remember { FirstAidContent.load(context) }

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

        // First aid steps (loaded from content file)
        FirstAidSteps(firstAidContent)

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
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp)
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
    val context = LocalContext.current
    Button(
        onClick = {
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
        shape = MaterialTheme.shapes.extraLarge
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
            Spacer(Modifier.width(12.dp))
            Text(
                text = stringResource(R.string.call_108),
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold
            )
        }
    }
}

@Composable
fun FirstAidSteps(content: FirstAidContent) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 8.dp),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(
                text = stringResource(R.string.first_aid_title),
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.primary
            )
            Spacer(Modifier.height(12.dp))
            content.steps.forEach { step ->
                FirstAidStep(step.order, step.text)
            }
        }
    }
}

@Composable
fun FirstAidStep(number: Int, text: String) {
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
            text = text,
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
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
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
                IconButton(onClick = { onUpdate(HandoverData.empty()) }) {
                    Icon(
                        imageVector = Icons.Filled.Delete,
                        contentDescription = stringResource(R.string.clear_case),
                        tint = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
            Spacer(Modifier.height(12.dp))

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
            Spacer(Modifier.height(16.dp))

            // Symptoms checklist
            Text(
                text = stringResource(R.string.symptoms_label),
                fontSize = 16.sp,
                fontWeight = FontWeight.Medium
            )
            Spacer(Modifier.height(8.dp))
            SymptomChecklist(
                selectedSymptoms = handover.symptoms,
                onChange = { newSymptoms ->
                    onUpdate(handover.copy(symptoms = newSymptoms))
                }
            )
            Spacer(Modifier.height(16.dp))

            // Photo + model guess placeholder
            HandoverPhotoSection(handover = handover)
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
                    colors = CheckboxDefaults.colors(
                        checkedColor = MaterialTheme.colorScheme.primary,
                        uncheckedColor = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                )
                Spacer(Modifier.width(12.dp))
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
fun HandoverPhotoSection(handover: HandoverData) {
    Column {
        Text(
            text = stringResource(R.string.photo_label),
            fontSize = 16.sp,
            fontWeight = FontWeight.Medium
        )
        Spacer(Modifier.height(8.dp))

        // Photo placeholder - will wire to camera/gallery in Week 3
        Card(
            modifier = Modifier
                .fillMaxWidth()
                .height(200.dp)
                .padding(vertical = 8.dp),
            colors = CardDefaults.cardColors(
                containerColor = MaterialTheme.colorScheme.surfaceContainerHighest
            )
        ) {
            Box(
                modifier = Modifier.fillMaxSize(),
                contentAlignment = Alignment.Center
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
            Spacer(Modifier.height(12.dp))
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
fun SafetyWarning() {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 16.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.secondaryContainer,
            contentColor = MaterialTheme.colorScheme.onSecondaryContainer
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp)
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
            Spacer(Modifier.width(12.dp))
            Text(
                text = stringResource(R.string.safety_warning),
                fontSize = 14.sp,
                modifier = Modifier.weight(1f)
            )
        }
    }
}
