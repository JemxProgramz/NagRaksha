package com.nagraksha.firstaid

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.viewModels
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Call
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.ViewModel
import androidx.navigation.compose.*
import com.nagraksha.firstaid.model.HandoverData
import com.nagraksha.firstaid.ui.*
import com.nagraksha.firstaid.ui.theme.NagRakshaTheme

class MainActivity : ComponentActivity() {
    private val currentCase by viewModels<CurrentCase>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            NagRakshaTheme {
                AppNavHost(currentCase)
            }
        }
    }
}

// Keep the case across tab changes and activity recreation, never on disk.
class CurrentCase : ViewModel() {
    var data by mutableStateOf(HandoverData.empty())
        private set
    var generation by mutableIntStateOf(0)
        private set

    fun clear() {
        generation++
        data = HandoverData.empty()
    }

    fun update(expected: Int, change: (HandoverData) -> HandoverData): Boolean {
        if (generation != expected) return false
        data = change(data)
        return true
    }
}

enum class Tab(val label: Int, val icon: Int, val shortLabel: Int = label) {
    Aid(R.string.nav_emergency, R.drawable.ic_aid),
    Case(R.string.nav_handover, R.drawable.ic_case, R.string.nav_case),
    Hospitals(R.string.nav_hospitals, R.drawable.ic_hospital, R.string.nav_care),
    Myths(R.string.nav_myths, R.drawable.ic_myths),
    About(R.string.nav_about, R.drawable.ic_info)
}

@Composable
fun AppNavHost(currentCase: CurrentCase) {
    val nav = rememberNavController()
    val entry by nav.currentBackStackEntryAsState()
    val active = entry?.destination?.route ?: Tab.Aid.name
    AppFrame(active, onSelect = { tab ->
        nav.navigate(tab.name) {
            popUpTo(Tab.Aid.name) { saveState = true }
            launchSingleTop = true
            restoreState = true
        }
    }) {
        NavHost(nav, startDestination = Tab.Aid.name) {
            composable(Tab.Aid.name) { EmergencyScreen() }
            // Handover card (bite time + symptoms)
            composable(Tab.Case.name) { key(currentCase.generation) { HandoverScreen(currentCase) } }
            composable(Tab.Hospitals.name) { HospitalScreen() }
            composable(Tab.Myths.name) { MythBusterScreen() }
            composable(Tab.About.name) { AboutScreen() }
        }
    }
}

@Composable
internal fun AppFrame(active: String, onSelect: (Tab) -> Unit, content: @Composable () -> Unit) {
    val shortLabels = LocalConfiguration.current.screenWidthDp < 328 * LocalDensity.current.fontScale
    Scaffold(
        topBar = { EmergencyHeader() },
        bottomBar = {
            Surface(shadowElevation = 5.dp) {
                NavigationBar(containerColor = MaterialTheme.colorScheme.surface) {
                    Tab.entries.forEach { tab ->
                        val selected = active == tab.name
                        NavigationBarItem(
                            selected = selected,
                            onClick = { if (!selected) onSelect(tab) },
                            icon = { Icon(painterResource(tab.icon), null) },
                            label = {
                                Text(
                                    stringResource(if (shortLabels) tab.shortLabel else tab.label),
                                    fontWeight = if (selected) FontWeight.Bold else FontWeight.Medium
                                )
                            },
                            colors = NavigationBarItemDefaults.colors(
                                selectedIconColor = MaterialTheme.colorScheme.primary,
                                selectedTextColor = MaterialTheme.colorScheme.primary,
                                indicatorColor = MaterialTheme.colorScheme.primaryContainer
                            )
                        )
                    }
                }
            }
        }
    ) { padding ->
        Box(Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.TopCenter) {
            Box(Modifier.widthIn(max = 640.dp).fillMaxSize()) { content() }
        }
    }
}

// Emergency header - always visible, high contrast
@Composable
private fun EmergencyHeader() {
    val context = LocalContext.current
    val compact = LocalConfiguration.current.screenWidthDp < 310 * LocalDensity.current.fontScale
    Surface {
        Row(
            Modifier.fillMaxWidth().statusBarsPadding().padding(horizontal = 20.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Icon(painterResource(R.drawable.ic_launcher), if (compact) stringResource(R.string.app_name) else null,
                Modifier.size(34.dp), tint = androidx.compose.ui.graphics.Color.Unspecified)
            if (compact) {
                Spacer(Modifier.weight(1f))
            } else {
                Text(
                    stringResource(R.string.app_name), Modifier.weight(1f),
                    fontSize = 21.sp, fontWeight = FontWeight.Bold, letterSpacing = (-0.6).sp,
                    color = MaterialTheme.colorScheme.onPrimaryContainer
                )
            }
            // Call 108 button - LARGE, never blocked
            Button(
                onClick = { dial(context, "108") },
                modifier = Modifier.heightIn(min = 48.dp),
                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.error),
                shape = RoundedCornerShape(16.dp),
                contentPadding = PaddingValues(horizontal = 16.dp, vertical = 10.dp)
            ) {
                Icon(Icons.Filled.Call, null, Modifier.size(20.dp))
                Spacer(Modifier.width(8.dp))
                Text(stringResource(R.string.call_108), fontWeight = FontWeight.Bold, fontSize = 17.sp)
            }
        }
    }
}
