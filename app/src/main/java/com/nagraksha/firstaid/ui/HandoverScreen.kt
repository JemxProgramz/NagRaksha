package com.nagraksha.firstaid.ui

import android.app.DatePickerDialog
import android.app.TimePickerDialog
import android.content.Context
import android.text.format.DateFormat
import android.widget.Toast
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import com.nagraksha.firstaid.CurrentCase
import com.nagraksha.firstaid.R
import com.nagraksha.firstaid.model.HandoverData
import com.nagraksha.firstaid.model.Symptom
import java.util.Calendar

@Composable
internal fun HandoverScreen(case: CurrentCase) {
    val generation = case.generation
    val data = case.data
    val context = LocalContext.current
    var confirmClear by remember { mutableStateOf(false) }
    Page {
        Banner(stringResource(R.string.handover_title), stringResource(R.string.handover_hint), R.drawable.clipboard)
        // Bite time
        Panel {
            Row(Modifier.fillMaxWidth().padding(vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                Icon(painterResource(R.drawable.ic_time), null, tint = MaterialTheme.colorScheme.primary)
                Spacer(Modifier.width(12.dp))
                Column(Modifier.weight(1f)) {
                    Text(stringResource(R.string.bite_time_label), style = MaterialTheme.typography.titleMedium)
                    Text(
                        data.biteTimeMillis?.let { DateFormat.format("d MMM yyyy, h:mm a", it).toString() }
                            ?: stringResource(R.string.unknown),
                        style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                TextButton(onClick = {
                    pickTime(context, data.biteTimeMillis) { time -> case.update(generation) { it.copy(biteTimeMillis = time) } }
                }) {
                    Text(stringResource(if (data.biteTimeMillis == null) R.string.set_time else R.string.edit_time))
                }
            }
        }
        // Title row with clear button
        Row(verticalAlignment = Alignment.CenterVertically) {
            SectionTitle(stringResource(R.string.symptoms_label), Modifier.weight(1f))
            TextButton(onClick = { confirmClear = true }, enabled = data != HandoverData.empty()) {
                Text(stringResource(R.string.clear_case))
            }
        }
        // Symptoms checklist
        Panel {
            Symptom.entries.forEachIndexed { index, symptom ->
                if (index > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                val selected = symptom in data.symptoms
                Row(
                    Modifier.fillMaxWidth().heightIn(min = 56.dp) // Minimum touch target
                        .toggleable(selected, role = Role.Checkbox) { checked ->
                            val symptoms = if (checked) data.symptoms + symptom else data.symptoms - symptom
                            case.update(generation) { it.copy(symptoms = symptoms) }
                        }.padding(vertical = 12.dp),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Checkbox(selected, onCheckedChange = null)
                    Text(stringResource(symptom.labelRes), Modifier.weight(1f))
                    if (symptom.urgent) {
                        Icon(Icons.Filled.Warning, stringResource(R.string.urgent), Modifier.size(18.dp),
                            tint = MaterialTheme.colorScheme.error)
                    }
                }
            }
        }
        Text(stringResource(R.string.storage_note), style = MaterialTheme.typography.bodyMedium)
        
        PhotoFlow(data.snakePhotoUri) { uri ->
            case.update(generation) {
                if (it.snakePhotoUri != uri) discardCapture(context, it.snakePhotoUri)
                it.copy(snakePhotoUri = uri)
            }
        }
    }
    if (confirmClear) {
        AlertDialog(
            onDismissRequest = { confirmClear = false },
            title = { Text(stringResource(R.string.clear_case)) },
            text = { Text(stringResource(R.string.confirm_clear)) },
            confirmButton = {
                TextButton(onClick = {
                    discardCapture(context, case.data.snakePhotoUri)
                    case.clear()
                    confirmClear = false
                }) { Text(stringResource(R.string.yes_clear), color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = {
                TextButton(onClick = { confirmClear = false }) { Text(stringResource(R.string.cancel)) }
            }
        )
    }
}

private fun pickTime(context: Context, initial: Long?, onPicked: (Long) -> Unit) {
    val time = Calendar.getInstance().apply {
        if (initial != null) timeInMillis = initial
    }
    DatePickerDialog(context, { _, year, month, day ->
        TimePickerDialog(context, { _, hour, minute ->
            time.set(year, month, day, hour, minute, 0)
            time.set(Calendar.MILLISECOND, 0)
            if (time.timeInMillis <= System.currentTimeMillis()) {
                onPicked(time.timeInMillis)
            } else {
                Toast.makeText(context, R.string.future_time, Toast.LENGTH_LONG).show()
            }
        }, time.get(Calendar.HOUR_OF_DAY), time.get(Calendar.MINUTE), DateFormat.is24HourFormat(context)).show()
    }, time.get(Calendar.YEAR), time.get(Calendar.MONTH), time.get(Calendar.DAY_OF_MONTH)).apply {
        datePicker.maxDate = System.currentTimeMillis()
        show()
    }
}
