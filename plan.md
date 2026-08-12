1. **MainActivity.kt**
   - Update `startDestination` so it does not default to `"permissions"`. It should be `if (pairedAddress != null) "home" else "scan"`.
   - Wait, `onboardingComplete` might be used for something else. I will just rely on `pairedAddress != null -> "home"` else `"scan"`. If `ScanScreen` requires permissions, it has its own logic for that.

2. **BleScanner.kt**
   - Update `hasPermissions` to only check for Bluetooth (and fine location on older versions). Remove `mic`, `dnd`, and `battery`.

3. **PermissionsScreen.kt**
   - Remove the `PermissionCard` for Battery Optimization and Notifications.
   - Adjust `allGranted` logic to remove `batteryOptimized` and `notificationsGranted`.

4. **AppCache.kt**
   - Add a new flow and setter for `notificationAndSongMirrorEnabled: Flow<Boolean>`. Default should be false? Or true? Let's say false.
   - `val NOTIFICATION_AND_SONG_MIRROR_ENABLED = booleanPreferencesKey("notification_and_song_mirror_enabled")`

5. **WatchScreen.kt**
   - Add a toggle for "Notification & Song Mirror".
   - Wrap the "Notification Access Card" with a check `if (notificationAndSongMirrorEnabled && !hasNotificationAccess)`.
   - Also, if they disable it (`onCheckedChange = { ... }`), check if they have Notification Access granted. If so, open `Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS` for them to revoke it, as requested by the user. "if already granted then revoke as well which is mapped only for this feature"

6. **MediaListenerService.kt & BleConnectionManager.kt**
   - Ideally, if `notificationAndSongMirrorEnabled` is false, `MediaListenerService` shouldn't forward data. Or we can just let the service handle it by checking the appCache. Actually, the user just asked for a toggle and it to prompt revocation. Adding the check in `MediaListenerService` or `BleConnectionManager` is good practice. In `MediaListenerService.onNotificationPosted` and `handleMetadataChange`, we could read the flag. But maybe it's simpler to just not connect the `connectionManagerRef` or just let the user revoke the permission. If the permission is revoked, `MediaListenerService` won't run anyway. I'll add a check in `BleConnectionManager` or `MediaListenerService` to ignore if not enabled.

7. **Pre-commit Instructions**
   - Follow standard pre-commit.
