# Quick Guide: Run App on Physical Android Phone

## Prerequisites ✅
- Dependencies are installed (done!)
- You have a physical Android phone

## Quick Steps

### 1. Enable Developer Options & USB Debugging on Your Phone

1. **Settings** → **About Phone** → Tap **Build Number** 7 times
2. Go back to **Settings** → **Developer Options** → Enable **USB Debugging**
3. Connect phone to computer via USB
4. When prompted on phone, tap **"Allow USB debugging"** and check **"Always allow from this computer"**

### 2. Start Metro Bundler (Terminal 1)

```powershell
cd "C:\Users\akram\OneDrive\Bureau\ai app\app"
npm start
```

Keep this running!

### 3. Run App on Your Phone (Terminal 2)

Open a NEW PowerShell window and run:

```powershell
cd "C:\Users\akram\OneDrive\Bureau\ai app\app"
npm run android
```

The app should:
- Build automatically
- Install on your phone
- Open on your phone

### 4. Use the App

Once it opens on your phone:
1. Select **"LiveKit Cloud Sandbox"** (should be selected by default)
2. Sandbox ID: `defom-ai-1pym8e` (should be pre-filled)
3. Room Name: Enter your room name (e.g., `agent-room`) or leave empty
4. Tap **"Connect"**

## If `npm run android` Doesn't Detect Your Phone

React Native should automatically detect your phone, but if it doesn't:

1. Make sure USB debugging is enabled (see Step 1)
2. Try unplugging and reconnecting the USB cable
3. Check your phone screen for USB debugging permission popup

## Alternative: Use Wi-Fi (No USB Required)

If you prefer Wi-Fi debugging:

1. Connect phone and computer to same Wi-Fi
2. Connect via USB first to set up
3. Run: `adb tcpip 5555` (if adb is available)
4. Find your phone's IP: Settings → About Phone → Status → IP address
5. Disconnect USB
6. Run: `adb connect YOUR_PHONE_IP:5555`
7. Then run `npm run android`

## That's It!

The app should install and run on your physical device. Once connected, you can test the LiveKit agent connection!

