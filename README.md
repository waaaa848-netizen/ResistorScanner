# Resistor Scanner (Android)

Point the camera at a resistor; the app reads the colour bands and shows the value.
The scanner page lives in `app/src/main/assets/index.html` and runs fully offline inside a WebView.

## Build the APK

**Option A, GitHub (nothing to install):** push this folder to a new GitHub repo.
Open the repo's **Actions** tab → **Build APK** → open the latest run → download
**ResistorScanner-apk** at the bottom. Unzip it to get `app-debug.apk`.

**Option B, Android Studio:** File → Open → this folder. Wait for Gradle sync,
then Build → Build App Bundle(s) / APK(s) → Build APK(s). The APK is at
`app/build/outputs/apk/debug/app-debug.apk`.

## Install on your phone
Copy `app-debug.apk` to the phone, open it, and allow "Install unknown apps" when asked.
Grant camera permission on first launch.
