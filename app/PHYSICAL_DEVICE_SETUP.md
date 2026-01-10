# Setting Up Physical Android Device

## Step 1: Enable Developer Options on Your Phone

1. Open **Settings** on your Android device
2. Go to **About Phone** (or **About Device**)
3. Find **Build Number** 
4. Tap **Build Number** 7 times until you see "You are now a developer!"

## Step 2: Enable USB Debugging

1. Go back to **Settings**
2. Find **Developer Options** (usually under System or Advanced)
3. Enable **Developer Options** toggle
4. Enable **USB Debugging**
5. (Optional) Enable **Stay Awake** (keeps screen on while charging)

## Step 3: Connect Your Phone

1. Connect your phone to your computer via USB cable
2. On your phone, you should see a popup asking "Allow USB debugging?"
3. Check **"Always allow from this computer"**
4. Tap **OK** or **Allow**

## Step 4: Verify Connection

Run this command in PowerShell to check if your device is detected:

```powershell
adb devices
```

You should see your device listed like:
```
List of devices attached
ABC123XYZ    device
```

If you see "unauthorized", check your phone for the USB debugging popup.

## Step 5: Configure App for Physical Device

### For LiveKit Cloud Sandbox (Default)

The app should work directly - just connect and use the Sandbox ID.

### If Using Custom Backend

If you're using a custom backend token server, you'll need to use your computer's IP address instead of `localhost`:

1. Find your computer's IP address:
   - Open Command Prompt or PowerShell
   - Run: `ipconfig`
   - Look for "IPv4 Address" under your active network adapter (usually starts with 192.168.x.x)

2. In the app, use: `http://192.168.x.x:3000` (replace with your actual IP)

**Important:** Make sure your phone and computer are on the same Wi-Fi network!

## Step 6: Run the App

```powershell
cd "C:\Users\akram\OneDrive\Bureau\ai app\app"
npm run android
```

The app should build and install on your physical device automatically!

## Troubleshooting

### Device Not Detected

1. Try a different USB cable
2. Try a different USB port
3. Restart adb:
   ```powershell
   adb kill-server
   adb start-server
   adb devices
   ```
4. Check USB debugging is enabled
5. Try revoking USB debugging authorizations in Developer Options and reconnect

### App Won't Install

1. Make sure USB debugging is enabled
2. Check that your device allows installation from unknown sources (if needed)
3. Try uninstalling the app from your phone first, then reinstall

### Build Errors

1. Clean the build:
   ```powershell
   cd android
   .\gradlew clean
   cd ..
   npm run android
   ```

### Network Issues (Backend Connection)

If using custom backend and can't connect:
1. Make sure phone and computer are on same Wi-Fi network
2. Make sure firewall allows connections on port 3000
3. Use your computer's IP address, not localhost
4. Test backend is accessible: open `http://YOUR_IP:3000/health` in phone's browser

## Quick Commands

```powershell
# Check connected devices
adb devices

# Restart adb if needed
adb kill-server
adb start-server

# View device logs (helpful for debugging)
adb logcat

# Install APK directly (alternative method)
adb install android/app/build/outputs/apk/debug/app-debug.apk

# Run app
npm run android
```

