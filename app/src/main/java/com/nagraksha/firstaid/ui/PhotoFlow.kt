package com.nagraksha.firstaid.ui

import android.content.ActivityNotFoundException
import android.content.Context
import android.graphics.Bitmap
import android.net.Uri
import android.widget.Toast
import androidx.compose.foundation.Image
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.produceState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.window.Dialog
import androidx.core.content.FileProvider
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.io.IOException
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.nagraksha.firstaid.R
import com.nagraksha.firstaid.model.DummyClassifier
import com.nagraksha.firstaid.model.HandoverData
import com.nagraksha.firstaid.util.BlurDetector

@Composable
fun PhotoFlow(
    handover: HandoverData,
    onUpdate: (HandoverData) -> Unit,
    onPhotoSelected: (Uri) -> Unit
) {
    val context = LocalContext.current
    var showRetakeDialog by remember { mutableStateOf(false) }
    var pendingUri by remember { mutableStateOf<Uri?>(null) }
    var blurAnalysis by remember { mutableStateOf<BlurDetector.BlurAnalysis?>(null) }

    val scope = rememberCoroutineScope()
    val currentCase by rememberUpdatedState(handover)
    val updateCase by rememberUpdatedState(onUpdate)

    fun acceptPhoto(uri: Uri) {
        // Run dummy classifier
        val result = DummyClassifier.classify()
        // Update handover with photo and model guess
        val previous = currentCase.snakePhotoUri
        updateCase(currentCase.copy(
            snakePhotoUri = uri,
            modelGuess = result.label,
            modelConfidence = result.confidence
        ))
        if (previous != uri) discardCapture(context, previous)
        onPhotoSelected(uri)
        pendingUri = null
        showRetakeDialog = false
    }

    fun cancelPending() {
        discardCapture(context, pendingUri)
        pendingUri = null
        showRetakeDialog = false
    }

    fun analyzePhoto(uri: Uri) {
        pendingUri = uri
        scope.launch {
            val analysis = withContext(Dispatchers.IO) { BlurDetector.analyze(context.contentResolver, uri) }
            if (pendingUri != uri) return@launch
            blurAnalysis = analysis
            // If blurry, show retake dialog (but NEVER block first aid access)
            when (analysis.result) {
                BlurDetector.BlurResult.BLURRY -> showRetakeDialog = true
                BlurDetector.BlurResult.ERROR -> {
                    cancelPending()
                    Toast.makeText(context, R.string.photo_unavailable, Toast.LENGTH_SHORT).show()
                }
                // Acceptable or good - proceed to classifier
                else -> acceptPhoto(uri)
            }
        }
    }

    // Camera launcher
    val takePictureLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.TakePicture()
    ) { success ->
        if (success) pendingUri?.let(::analyzePhoto) else cancelPending()
    }

    // Gallery launcher
    val pickImageLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.GetContent()
    ) { uri ->
        cancelPending()
        uri?.let(::analyzePhoto)
    }

    fun retakePhoto() {
        cancelPending()
        blurAnalysis = null
        // Re-open camera
        try {
            val uri = createImageUri(context)
            pendingUri = uri
            takePictureLauncher.launch(uri)
        } catch (_: ActivityNotFoundException) {
            cancelPending()
            Toast.makeText(context, R.string.photo_unavailable, Toast.LENGTH_SHORT).show()
        } catch (_: IOException) {
            Toast.makeText(context, R.string.photo_unavailable, Toast.LENGTH_SHORT).show()
        }
    }

    fun useAnyway() {
        // User chose to use blurry photo anyway
        pendingUri?.let(::acceptPhoto)
    }

    fun clearPhoto() {
        discardCapture(context, currentCase.snakePhotoUri)
        updateCase(currentCase.copy(snakePhotoUri = null, modelGuess = null, modelConfidence = 0f))
        blurAnalysis = null
        cancelPending()
    }

    // Photo button row
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        // Camera button
        Button(
            onClick = ::retakePhoto,
            modifier = Modifier
                .weight(1f, fill = true)
                .height(56.dp),
            colors = androidx.compose.material3.ButtonDefaults.buttonColors(
                containerColor = androidx.compose.material3.MaterialTheme.colorScheme.primary
            )
        ) {
            Row(
                horizontalArrangement = Arrangement.Center,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(text = stringResource(R.string.take_photo), fontSize = 16.sp, fontWeight = FontWeight.Medium)
            }
        }

        // Gallery button
        Button(
            onClick = { pickImageLauncher.launch("image/*") },
            modifier = Modifier
                .weight(1f, fill = true)
                .height(56.dp),
            colors = androidx.compose.material3.ButtonDefaults.buttonColors(
                containerColor = androidx.compose.material3.MaterialTheme.colorScheme.secondary
            )
        ) {
            Row(
                horizontalArrangement = Arrangement.Center,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(text = stringResource(R.string.choose_gallery), fontSize = 16.sp, fontWeight = FontWeight.Medium)
            }
        }
    }

    // Photo preview + model guess
    handover.snakePhotoUri?.let { uri ->
        Column(modifier = Modifier.fillMaxWidth().padding(vertical = 16.dp)) {
            // Photo preview
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(200.dp)
                    .padding(horizontal = 4.dp)
            ) {
                // Load and display image
                val preview by produceState<Bitmap?>(null, uri) {
                    value = withContext(Dispatchers.IO) {
                        runCatching { BlurDetector.decodePhoto(context.contentResolver, uri) }.getOrNull()
                    }
                }
                preview?.let { bitmap ->
                    Image(bitmap.asImageBitmap(), stringResource(R.string.snake_photo),
                        modifier = Modifier.fillMaxSize(), contentScale = ContentScale.Fit)
                }

                // Blur indicator overlay
                blurAnalysis?.let { analysis ->
                    if (analysis.result != BlurDetector.BlurResult.GOOD) {
                        Box(
                            modifier = Modifier
                                .fillMaxSize()
                                .padding(12.dp),
                            contentAlignment = androidx.compose.ui.Alignment.TopEnd
                        ) {
                            Card(
                                colors = CardDefaults.cardColors(
                                    containerColor = when (analysis.result) {
                                        BlurDetector.BlurResult.BLURRY -> Color.Red.copy(alpha = 0.9f)
                                        BlurDetector.BlurResult.ACCEPTABLE -> MaterialTheme.colorScheme.primary
                                        else -> Color.Green.copy(alpha = 0.9f)
                                    }
                                )
                            ) {
                                Text(
                                    text = "${analysis.message} (${analysis.variance / 1000})",
                                    color = Color.White,
                                    fontSize = 12.sp,
                                    modifier = Modifier.padding(8.dp)
                                )
                            }
                        }
                    }
                }

                // Clear button
                Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = androidx.compose.ui.Alignment.TopStart
                ) {
                    androidx.compose.material3.IconButton(onClick = ::clearPhoto) {
                        Icon(Icons.Filled.Close, contentDescription = stringResource(R.string.remove_photo), tint = Color.White, modifier = Modifier.padding(8.dp))
                    }
                }
            }

            // Model guess card
            if (handover.modelGuess != null) {
                Text(stringResource(R.string.demo_photo_result), modifier = Modifier.padding(top = 12.dp))
            }
        }
    }

    // Retake dialog (never blocks first aid access)
    if (showRetakeDialog) {
        Dialog(
            onDismissRequest = ::cancelPending,
            properties = androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth = false)
        ) {
            Card(
                modifier = Modifier.fillMaxWidth().padding(16.dp),
                elevation = CardDefaults.cardElevation(defaultElevation = 8.dp)
            ) {
                Column(modifier = Modifier.padding(24.dp)) {
                    Text(
                        text = "Blurry Photo Detected",
                        fontSize = 20.sp,
                        fontWeight = FontWeight.Bold
                    )
                    androidx.compose.foundation.layout.Spacer(Modifier.padding(vertical = 16.dp))
                    Text(
                        text = stringResource(R.string.photo_blurry),
                        fontSize = 16.sp
                    )
                    androidx.compose.foundation.layout.Spacer(Modifier.padding(vertical = 24.dp))
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Button(
                            onClick = ::retakePhoto,
                            modifier = Modifier.weight(1f, fill = true),
                            colors = androidx.compose.material3.ButtonDefaults.buttonColors(
                                containerColor = androidx.compose.material3.MaterialTheme.colorScheme.primary
                            )
                        ) {
                            Text(text = "Retake Photo", fontWeight = FontWeight.Medium)
                        }
                        Button(
                            onClick = ::useAnyway,
                            modifier = Modifier.weight(1f, fill = true),
                            colors = androidx.compose.material3.ButtonDefaults.buttonColors(
                                containerColor = androidx.compose.material3.MaterialTheme.colorScheme.secondary
                            )
                        ) {
                            Text(text = stringResource(R.string.photo_use_anyway), fontWeight = FontWeight.Medium)
                        }
                    }
                }
            }
        }
    }
}

/** Create a temporary, private URI that the camera app can write to. */
private fun createImageUri(context: Context): Uri {
    val directory = File(context.cacheDir, "case-photos")
    directory.mkdirs()
    val photo = File.createTempFile("case-", ".jpg", directory)
    return FileProvider.getUriForFile(context, "${context.packageName}.casephotos", photo)
}

internal fun discardCapture(context: Context, uri: Uri?) {
    if (uri?.authority == "${context.packageName}.casephotos") {
        context.contentResolver.delete(uri, null, null)
    }
}
