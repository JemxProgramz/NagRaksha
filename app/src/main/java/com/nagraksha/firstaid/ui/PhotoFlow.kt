package com.nagraksha.firstaid.ui

import android.content.ContentResolver
import android.net.Uri
import android.provider.MediaStore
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
import androidx.compose.material.icons.filled.CameraAlt
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Image
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Dialog
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.nagraksha.firstaid.R
import com.nagraksha.firstaid.model.ClassifierResult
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
    var showPhotoSourceDialog by remember { mutableStateOf(false) }
    var showRetakeDialog by remember { mutableStateOf(false) }
    var pendingUri by remember { mutableStateOf<Uri?>(null) }
    var blurAnalysis by remember { mutableStateOf<BlurDetector.BlurAnalysis?>(null) }
    var classifierResult by remember { mutableStateOf<ClassifierResult?>(null) }
    
    // Camera launcher
    val takePictureLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.TakePicture()
    ) { success ->
        if (success) {
            pendingUri?.let { uri ->
                analyzePhoto(uri)
            }
        }
    }
    
    // Gallery launcher
    val pickImageLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.GetContent()
    ) { uri ->
        uri?.let { analyzePhoto(it) }
    }
    
    fun analyzePhoto(uri: Uri) {
        val analysis = BlurDetector.analyze(context.contentResolver, uri)
        blurAnalysis = analysis
        
        // If blurry, show retake dialog (but NEVER block first aid access)
        if (analysis.result == BlurDetector.BlurResult.BLURRY) {
            showRetakeDialog = true
        } else {
            // Acceptable or good - proceed to classifier
            acceptPhoto(uri, analysis)
        }
    }
    
    fun acceptPhoto(uri: Uri, analysis: BlurDetector.BlurAnalysis) {
        // Run dummy classifier
        val result = DummyClassifier.classify()
        classifierResult = result
        
        // Update handover with photo and model guess
        val newHandover = handover.copy(
            snakePhotoUri = uri,
            modelGuess = result.label,
            modelConfidence = result.confidence
        )
        onUpdate(newHandover)
        onPhotoSelected(uri)
        
        pendingUri = null
        showRetakeDialog = false
    }
    
    fun retakePhoto() {
        showRetakeDialog = false
        pendingUri = null
        blurAnalysis = null
        // Re-open camera
        takePictureLauncher.launch(createImageUri())
    }
    
    fun useAnyway() {
        // User chose to use blurry photo anyway
        blurAnalysis?.let { analysis ->
            acceptPhoto(pendingUri!!, analysis)
        }
    }
    
    fun clearPhoto() {
        val newHandover = handover.copy(
            snakePhotoUri = null,
            modelGuess = null,
            modelConfidence = 0f
        )
        onUpdate(newHandover)
        classifierResult = null
        blurAnalysis = null
        pendingUri = null
    }
    
    // Photo button row
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        // Camera button
        Button(
            onClick = {
                val uri = createImageUri()
                pendingUri = uri
                takePictureLauncher.launch(uri)
            },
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
                Icon(Icons.Filled.CameraAlt, contentDescription = null, modifier = Modifier.size(24.dp))
                androidx.compose.foundation.layout.Spacer(Modifier.padding(horizontal = 8.dp))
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
                Icon(Icons.Filled.Image, contentDescription = null, modifier = Modifier.size(24.dp))
                androidx.compose.foundation.layout.Spacer(Modifier.padding(horizontal = 8.dp))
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
                androidx.compose.ui.layout.Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = androidx.compose.ui.Alignment.Center
                ) {
                    // Load and display image
                    androidx.compose.foundation.Image(
                        painter = androidx.compose.foundation.rememberImagePainter(uri),
                        contentDescription = "Snake photo",
                        contentScale = androidx.compose.ui.layout.ContentScale.FitCenter,
                        modifier = Modifier.fillMaxSize()
                    )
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
                                        BlurDetector.BlurResult.ACCEPTABLE -> Color.Orange.copy(alpha = 0.9f)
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
                    androidx.compose.material3.IconButton(onClick = clearPhoto) {
                        Icon(Icons.Filled.Close, contentDescription = "Remove photo", tint = Color.White, modifier = Modifier.padding(8.dp))
                    }
                }
            }
            
            // Model guess card
            classifierResult?.let { result ->
                Card(
                    modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
                    elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
                    colors = CardDefaults.cardColors(
                        containerColor = if (result.isVenomous) 
                            androidx.compose.material3.MaterialTheme.colorScheme.errorContainer
                        else 
                            androidx.compose.material3.MaterialTheme.colorScheme.secondaryContainer
                    )
                ) {
                    Column(modifier = Modifier.padding(16.dp)) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text(
                                text = stringResource(R.string.model_guess_label),
                                fontSize = 16.sp,
                                fontWeight = FontWeight.Medium
                            )
                            Text(
                                text = result.safetyBadge,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold,
                                color = if (result.isVenomous) Color.Red else Color.Green
                            )
                        }
                        androidx.compose.foundation.layout.Spacer(Modifier.padding(vertical = 8.dp))
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text(
                                text = result.displayName,
                                fontSize = 18.sp,
                                fontWeight = FontWeight.Bold
                            )
                            Text(
                                text = "${(result.confidence * 100).toInt()}%",
                                fontSize = 16.sp,
                                color = androidx.compose.material3.MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                        androidx.compose.foundation.layout.Spacer(Modifier.padding(vertical = 4.dp))
                        Text(
                            text = if (result.isVenomous) 
                                "⚠ This is a venomous snake group. Seek medical help immediately."
                            else
                                "This appears to be a non-snake. Still seek medical evaluation for any bite.",
                            fontSize = 13.sp,
                            color = androidx.compose.material3.MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }
        }
    }
    
    // Retake dialog (never blocks first aid access)
    if (showRetakeDialog) {
        Dialog(
            onDismissRequest = { showRetakeDialog = false },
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
                        text = "The photo is blurry (variance: ${blurAnalysis?.variance?.div(1000)}). This may affect identification accuracy.\n\nYou can still use this photo, but a clearer photo is recommended.",
                        fontSize = 16.sp
                    )
                    androidx.compose.foundation.layout.Spacer(Modifier.padding(vertical = 24.dp))
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Button(
                            onClick = retakePhoto,
                            modifier = Modifier.weight(1f, fill = true),
                            colors = androidx.compose.material3.ButtonDefaults.buttonColors(
                                containerColor = androidx.compose.material3.MaterialTheme.colorScheme.primary
                            )
                        ) {
                            Text(text = "Retake Photo", fontWeight = FontWeight.Medium)
                        }
                        Button(
                            onClick = useAnyway,
                            modifier = Modifier.weight(1f, fill = true),
                            colors = androidx.compose.material3.ButtonDefaults.buttonColors(
                                containerColor = androidx.compose.material3.MaterialTheme.colorScheme.secondary
                            )
                        ) {
                            Text(text = "Use Anyway", fontWeight = FontWeight.Medium)
                        }
                    }
                }
            }
        }
    }
}

/**
 * Create a URI for camera capture using MediaStore.
 * Uses MediaStore to insert a placeholder entry, then returns the URI for camera to write to.
 */
private fun createImageUri(): Uri {
    val context = LocalContext.current
    val contentValues = android.content.ContentValues().apply {
        put(MediaStore.Images.Media.TITLE, "nagraksha_${System.currentTimeMillis()}")
        put(MediaStore.Images.Media.DISPLAY_NAME, "nagraksha_${System.currentTimeMillis()}.jpg")
        put(MediaStore.Images.Media.MIME_TYPE, "image/jpeg")
        put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/NagRaksha")
    }
    return context.contentResolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, contentValues)
        ?: MediaStore.Images.Media.EXTERNAL_CONTENT_URI
}