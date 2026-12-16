package com.nagraksha.firstaid.ui

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.colorResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.nagraksha.firstaid.R
import com.nagraksha.firstaid.content.HospitalContent
import com.nagraksha.firstaid.model.Hospital

@Composable
fun HospitalScreen() {
    val context = androidx.compose.ui.platform.LocalContext.current
    val hospitalList = HospitalContent.load(context)

    Column(modifier = Modifier.fillMaxSize()) {
        // Header
        androidx.compose.material3.TopAppBar(
            title = { Text(text = stringResource(R.string.hospital_title)) },
            colors = androidx.compose.material3.TopAppBarDefaults.topAppBarColors(
                containerColor = androidx.compose.material3.MaterialTheme.colorScheme.primary,
                titleContentColor = androidx.compose.material3.MaterialTheme.colorScheme.onPrimary
            )
        )

        // Hospital list
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = androidx.compose.foundation.layout.PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            items(hospitalList.verifiedHospitals()) { hospital ->
                HospitalCard(hospital = hospital)
            }
        }

        // Disclaimer
        androidx.compose.material3.Card(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            colors = CardDefaults.cardColors(
                containerColor = androidx.compose.material3.MaterialTheme.colorScheme.secondaryContainer
            )
        ) {
            androidx.compose.foundation.layout.Box(
                modifier = Modifier.padding(16.dp)
            ) {
                Text(
                    text = stringResource(R.string.hospital_disclaimer),
                    fontSize = 12.sp,
                    color = androidx.compose.material3.MaterialTheme.colorScheme.onSecondaryContainer
                )
            }
        }
    }
}

@Composable
fun HospitalCard(hospital: Hospital) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (hospital.hasASV()) androidx.compose.material3.MaterialTheme.colorScheme.surface
            else androidx.compose.material3.MaterialTheme.colorScheme.surfaceContainerHighest
        )
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            // Name + ASV badge
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = hospital.name,
                    fontSize = 18.sp,
                    fontWeight = FontWeight.Bold
                )
                if (hospital.hasASV()) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(
                            imageVector = Icons.Filled.CheckCircle,
                            contentDescription = null,
                            tint = androidx.compose.material3.MaterialTheme.colorScheme.primary,
                            modifier = Modifier.size(20.dp)
                        )
                        androidx.compose.foundation.layout.Spacer(Modifier.padding(horizontal = 4.dp))
                        Text(
                            text = "ASV Available",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Medium,
                            color = androidx.compose.material3.MaterialTheme.colorScheme.primary
                        )
                    }
                } else {
                    Row(
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(
                            imageVector = Icons.Filled.Warning,
                            contentDescription = null,
                            tint = androidx.compose.material3.MaterialTheme.colorScheme.error,
                            modifier = Modifier.size(20.dp)
                        )
                        androidx.compose.foundation.layout.Spacer(Modifier.padding(horizontal = 4.dp))
                        Text(
                            text = "No ASV - Refer",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Medium,
                            color = androidx.compose.material3.MaterialTheme.colorScheme.error
                        )
                    }
                }
            }

            androidx.compose.foundation.layout.Spacer(Modifier.padding(vertical = 8.dp))

            // Type + Address
            Text(
                text = "${hospital.hospitalType} • ${hospital.address}",
                fontSize = 14.sp,
                color = androidx.compose.material3.MaterialTheme.colorScheme.onSurfaceVariant
            )

            // ASV details
            if (hospital.hasASV()) {
                androidx.compose.foundation.layout.Spacer(Modifier.padding(vertical = 4.dp))
                Text(
                    text = "Stock: ${hospital.asvStock} | Confirmed: ${hospital.asvConfirmedBy} (${hospital.asvConfirmedDate})",
                    fontSize = 12.sp,
                    color = androidx.compose.material3.MaterialTheme.colorScheme.primary
                )
            }

            androidx.compose.foundation.layout.Spacer(Modifier.padding(vertical = 12.dp))

            // Action buttons
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Button(
                    onClick = { callHospital(context, hospital) },
                    modifier = Modifier.weight(1f, fill = true),
                    colors = androidx.compose.material3.ButtonDefaults.buttonColors(
                        containerColor = androidx.compose.material3.MaterialTheme.colorScheme.primary
                    )
                ) {
                    Row(
                        horizontalArrangement = Arrangement.Center,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(
                            imageVector = Icons.Filled.Call,
                            contentDescription = null,
                            modifier = Modifier.size(20.dp)
                        )
                        androidx.compose.foundation.layout.Spacer(Modifier.padding(horizontal = 8.dp))
                        Text(text = stringResource(R.string.call_hospital), fontSize = 14.sp)
                    }
                }

                Button(
                    onClick = { openMaps(context, hospital) },
                    modifier = Modifier.weight(1f, fill = true),
                    colors = androidx.compose.material3.ButtonDefaults.buttonColors(
                        containerColor = androidx.compose.material3.MaterialTheme.colorScheme.secondary
                    )
                ) {
                    Row(
                        horizontalArrangement = Arrangement.Center,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(
                            imageVector = Icons.Filled.LocationOn,
                            contentDescription = null,
                            modifier = Modifier.size(20.dp)
                        )
                        androidx.compose.foundation.layout.Spacer(Modifier.padding(horizontal = 8.dp))
                        Text(text = stringResource(R.string.open_map), fontSize = 14.sp)
                    }
                }
            }
        }
    }
}

private fun callHospital(context: android.content.Context, hospital: Hospital) {
    val intent = Intent(Intent.ACTION_DIAL).apply {
        data = Uri.parse(hospital.phoneUri())
        flags = Intent.FLAG_ACTIVITY_NEW_TASK
    }
    context.startActivity(intent)
}

private fun openMaps(context: android.content.Context, hospital: Hospital) {
    val intent = Intent(Intent.ACTION_VIEW).apply {
        data = Uri.parse(hospital.mapsUri())
        flags = Intent.FLAG_ACTIVITY_NEW_TASK
    }
    // Check if maps app exists
    if (intent.resolveActivity(context.packageManager) != null) {
        context.startActivity(intent)
    } else {
        // Fallback: open in browser
        val browserIntent = Intent(Intent.ACTION_VIEW).apply {
            data = Uri.parse("https://www.google.com/maps/search/?api=1&query=${hospital.coordinates.lat},${hospital.coordinates.lng}")
            flags = Intent.FLAG_ACTIVITY_NEW_TASK
        }
        context.startActivity(browserIntent)
    }
}