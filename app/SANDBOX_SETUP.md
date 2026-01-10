# LiveKit Cloud Sandbox Setup

Your app now supports **LiveKit Cloud Sandbox API** for easy token generation! This is perfect for development and testing.

## What is LiveKit Cloud Sandbox?

The Sandbox API is a hosted token service provided by LiveKit Cloud. It generates tokens for you without requiring your own backend server.

**Important:** This is for **development and prototyping only**. For production, you must use your own secure backend server.

## Your Sandbox Configuration

- **Sandbox ID:** `defom-ai-1pym8e`
- **API Endpoint:** `https://cloud-api.livekit.io/api/sandbox/connection-details`

## How to Use

### 1. In the App

1. Open the app
2. Make sure **"LiveKit Cloud Sandbox"** is selected (default)
3. Enter your **Sandbox ID:** `defom-ai-1pym8e`
4. (Optional) Enter a **Room Name** - if you leave it empty, a random room will be created
5. (Optional) Enter a **Participant Name** - if you leave it empty, a random identity will be used
6. Tap **"Connect"**

That's it! The app will:
- Call the Sandbox API with your sandbox ID
- Get back a token, server URL, room name, and participant name
- Connect to LiveKit automatically

### 2. Room Names

**Option A: Specify a room name**
- Enter a room name (e.g., `"agent-room"`)
- Your agent **must join this same room** for you to connect
- Useful for consistent testing with a specific agent

**Option B: Let it generate a random room**
- Leave room name empty
- A random room will be created
- Check the console/logs to see what room was generated
- Your agent would need to know this room name to join

### 3. API Request/Response Format

**Request:**
```javascript
POST https://cloud-api.livekit.io/api/sandbox/connection-details
Headers:
  X-Sandbox-ID: defom-ai-1pym8e
  Content-Type: application/json
Body:
{
  "room_name": "agent-room",      // Optional
  "participant_name": "user"       // Optional
}
```

**Response:**
```json
{
  "serverUrl": "wss://your-project.livekit.cloud",
  "participantToken": "eyJhbGc...",  // Valid for 15 minutes
  "roomName": "agent-room",
  "participantName": "user"
}
```

## Switching to Custom Backend

If you want to use your own backend server instead:

1. Tap the **"Custom Backend"** option in the UI
2. Enter your backend server URL
3. Enter LiveKit Server URL
4. Enter Room Name (required)
5. Enter Participant Name (required)
6. Connect

See `backend-token-server-example.js` for an example backend implementation.

## Security Notes

⚠️ **Sandbox tokens are valid for 15 minutes only**

⚠️ **Sandbox API is for development only** - it's not secure for production use

✅ **For production:** Use your own backend server with proper authentication

## Troubleshooting

**Error: "Failed to generate token from LiveKit Cloud"**
- Check that your Sandbox ID is correct: `defom-ai-1pym8e`
- Verify you have internet connectivity
- Check that your LiveKit Cloud project is active

**Agent not visible in room**
- Make sure your agent is configured to join the same room name
- Check agent logs to see which room it's joining
- Verify the room name matches exactly (case-sensitive)

**Connection successful but can't hear/see agent**
- Check that your agent has audio/video enabled
- Verify permissions are granted in the app
- Check network connectivity

## Example Usage Flow

1. **App:** User enters sandbox ID `defom-ai-1pym8e` and room name `agent-room`
2. **App:** Calls Sandbox API
3. **Sandbox API:** Returns token + server URL + room info
4. **App:** Connects to LiveKit server using returned token
5. **Agent:** Must also be in room `agent-room` for connection to work
6. **Result:** You're connected and can communicate with the agent!

