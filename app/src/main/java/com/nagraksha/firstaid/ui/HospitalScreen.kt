package com.nagraksha.firstaid.ui

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.Toast
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.nagraksha.firstaid.R
import com.nagraksha.firstaid.content.HospitalContent
import com.nagraksha.firstaid.model.Hospital

@Composable
fun HospitalScreen() {
    val context = LocalContext.current
    val directory = remember(context) { HospitalContent.load(context) }
    val verified = remember(directory) { directory.verifiedHospitals() }
    Page {
        // Header
        Banner(stringResource(R.string.hospital_title), "${directory.district}, ${directory.state}", R.drawable.hospital)
        // Hospital list
        if (verified.isEmpty()) {
            Panel {
                Column(
                    Modifier.fillMaxWidth().padding(horizontal = 6.dp, vertical = 30.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Icon(painterResource(R.drawable.ic_time), null, Modifier.size(36.dp), tint = MaterialTheme.colorScheme.primary)
                    Text(stringResource(R.string.directory_pending), fontWeight = FontWeight.Bold,
                        style = MaterialTheme.typography.titleLarge, textAlign = TextAlign.Center)
                    Text(stringResource(R.string.directory_explanation), textAlign = TextAlign.Center,
                        color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
        } else {
            // Disclaimer
            Text(stringResource(R.string.hospital_disclaimer))
            verified.forEach { HospitalCard(it) }
        }
    }
}

@Composable
private fun HospitalCard(hospital: Hospital) {
    val context = LocalContext.current
    Panel {
        Column(Modifier.padding(vertical = 16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            // Name + ASV badge
            SectionTitle(hospital.name)
            // Type + Address
            Text(hospital.hospitalType, style = MaterialTheme.typography.labelLarge)
            Text(hospital.address)
            // ASV details
            Text(stringResource(R.string.stock_record, hospital.asvConfirmedDate), color = MaterialTheme.colorScheme.primary)
            // Action buttons
            Button(onClick = { dial(context, hospital.phone) }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                Icon(Icons.Filled.Call, null)
                Spacer(Modifier.width(8.dp))
                Text(hospital.phone)
            }
            OutlinedButton(onClick = { openMaps(context, hospital) }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                Icon(Icons.Filled.LocationOn, null)
                Spacer(Modifier.width(8.dp))
                Text(stringResource(R.string.open_map))
            }
        }
    }
}

private fun Context.open(intent: Intent): Boolean = try {
    startActivity(intent)
    true
} catch (_: ActivityNotFoundException) {
    false
} catch (_: SecurityException) {
    false
}

internal fun dial(context: Context, number: String) {
    // Fallback to dialer (no permission needed)
    if (!context.open(Intent(Intent.ACTION_DIAL, Uri.fromParts("tel", number, null)))) {
        Toast.makeText(context, context.getString(R.string.dial_error, number), Toast.LENGTH_LONG).show()
    }
}

private fun openMaps(context: Context, hospital: Hospital) {
    // Check if maps app exists
    if (context.open(Intent(Intent.ACTION_VIEW, Uri.parse(hospital.mapsUri())))) return
    // Fallback: open in browser
    val location = hospital.coordinates
    val uri = Uri.parse("https://www.google.com/maps/search/?api=1&query=${location.lat},${location.lng}")
    if (!context.open(Intent(Intent.ACTION_VIEW, uri))) {
        Toast.makeText(context, hospital.address, Toast.LENGTH_LONG).show()
    }
}
