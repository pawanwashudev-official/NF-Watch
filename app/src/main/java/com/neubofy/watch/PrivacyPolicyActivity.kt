package com.neubofy.watch

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.neubofy.watch.ui.theme.NFWatchTheme

/**
 * Required by Health Connect — shows privacy policy when user checks
 * permission rationale in Health Connect settings.
 */
class PrivacyPolicyActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            NFWatchTheme {
                PrivacyPolicyScreen()
            }
        }
    }
}

@Composable
private fun PrivacyPolicyScreen() {
    Surface(
        modifier = Modifier.fillMaxSize(),
        color = MaterialTheme.colorScheme.background
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp)
        ) {
            Text(
                "NF Watch Privacy Policy",
                style = MaterialTheme.typography.headlineMedium,
                fontWeight = FontWeight.Bold
            )
            Spacer(modifier = Modifier.height(24.dp))
            Text(
                """NF Watch is designed with privacy as its core principle.

• ALL health & activity data stays on your device inside Health Connect.

• Internet access is used exclusively for weather sync via Open-Meteo and checking official app updates via GitHub Releases. No personal or health data is ever transmitted.

• Health data (heart rate, steps, sleep, SpO2) is stored in Android Health Connect — the operating system's health data store. You control this data through Health Connect settings.

• Device Administrator permission is used exclusively to allow you to instantly lock your phone remotely via the watch's Find Phone or Camera Button features.

• Notification Listener access is used exclusively to securely mirror your selected notifications and media playback controls to your watch. No notification content is stored on the phone.

• NF Watch only uses Bluetooth to communicate with your GoBoult smartwatch. No other wireless communication occurs.

• No analytics, tracking, or telemetry of any kind.

• No advertisements.

Developer: Pawan Washudev
Package: com.neubofy.watch""",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onBackground
            )
        }
    }
}
