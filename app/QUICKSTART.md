# Quick Start Guide

## Prerequisites

1. **Backend Token Server**: You MUST set up a backend server to generate tokens. See `backend-token-server-example.js` for a Node.js example.

## Quick Setup Steps

### 1. Set Up Backend Token Server

First, set up your backend token server:

```bash
# In a separate directory or on a server
npm install express livekit-server-sdk dotenv
# Copy backend-token-server-example.js
# Create .env file with LIVEKIT_API_KEY and LIVEKIT_API_SECRET
node backend-token-server-example.js
```

Your backend should be running on `http://localhost:3000` (or configure as needed).

### 2. Initialize React Native Project

If starting fresh:

```bash
npx react-native init LiveKitAgentApp --version 0.73.0
cd LiveKitAgentApp
```

Then copy all files from this `app` directory into your project.

### 3. Install Dependencies

```bash
npm install @livekit/react-native @livekit/react-native-webrtc livekit-client
```

### 4. Configure Backend URL

Update `src/utils/token.js` with your backend URL, or use the UI to enter it.

- **Android Emulator**: Use `http://10.0.2.2:3000`
- **iOS Simulator**: Use `http://localhost:3000`
- **Physical Device**: Use your computer's IP (e.g., `http://192.168.1.100:3000`)

### 5. Run the App

**Android:**
```bash
npm run android
```

**iOS (macOS only):**
```bash
cd ios
pod install
cd ..
npm run ios
```

### 6. Connect to Agent

1. Enter your LiveKit server URL (e.g., `wss://app-alxp1dz5.livekit.cloud`)
2. Enter your backend token server URL
3. Tap "Connect"
4. The app will connect to your LiveKit agent room

## Important Notes

- **Never expose API secrets in the mobile app**
- Always generate tokens on your backend server
- The backend URL must be accessible from your device/emulator
- Make sure your LiveKit agent is running and connected to the same room

## Troubleshooting

### "Failed to generate token" error
- Check that your backend server is running
- Verify the backend URL is correct for your platform
- Check backend server logs for errors
- Ensure LIVEKIT_API_KEY and LIVEKIT_API_SECRET are set in backend .env

### Connection issues
- Verify LiveKit server URL is correct
- Check that your agent is running
- Ensure room name matches between app and agent
- Check network connectivity

### Audio/Video not working
- Grant camera and microphone permissions
- Check that permissions are requested in the app
- Verify native modules are properly linked

