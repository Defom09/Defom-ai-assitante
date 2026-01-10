# Understanding Room Connection in LiveKit

## How Rooms Work

In LiveKit, **rooms** are virtual meeting spaces where participants (users and agents) can connect and communicate. For your app to connect to your AI agent, they must both join the **same room**.

## The Token and Room Name

When you generate a LiveKit access token, you **must specify the room name**. This is critical:

1. **The token includes the room name** in the `VideoGrant` when it's created
2. **The participant can ONLY join that specific room** - the token restricts access
3. **Your agent must be in the same room** for communication to work

## Flow

```
Mobile App                    Token Server                  LiveKit Server                  Agent
    |                              |                             |                           |
    |-- Request token ----------->|                             |                           |
    |  (roomName: "agent-room")   |                             |                           |
    |                              |-- Generate token ---------->|                           |
    |                              |  (grants access to          |                           |
    |                              |   "agent-room" only)        |                           |
    |<-- Return token -------------|                             |                           |
    |                              |                             |                           |
    |-- Connect with token ------->|                             |                           |
    |                              |                             |-- Join "agent-room" ----->|
    |                              |                             |                           |
    |                              |                             |<-- Agent in same room ----|
    |                              |                             |                           |
    |<-- Connected! Can now communicate with agent --------------|
```

## What You Need to Configure

### 1. In Your Mobile App (`src/App.js`)

```javascript
const [roomName, setRoomName] = useState('agent-room');
```

**This is the room name you want to join.** It's now configurable in the UI.

### 2. In Your Token Server (`backend-token-server-example.js`)

```javascript
const videoGrant = {
  room: roomName,  // This comes from the request body
  roomJoin: true,
  canPublish: true,
  canSubscribe: true,
};
```

**The token server receives the room name from your app and includes it in the token grant.**

### 3. In Your Agent

Your LiveKit agent joins rooms based on the `JobContext` it receives. When using LiveKit Cloud or agents framework:
- The agent automatically joins the room specified in the job
- You can configure room assignment in your agent deployment

## Matching Room Names

**Critical:** The room name must be **identical** in:
1. ✅ Your mobile app (what you enter in the UI)
2. ✅ The token server (included in the token grant)
3. ✅ Your agent configuration (the room it joins)

If they don't match:
- ❌ Your app might join an empty room (no agent)
- ❌ Your agent might be in a different room (you won't see it)
- ❌ No communication will happen

## Default Room Name

The default room name in the app is set to `'agent-room'`. You can:
- Keep it if your agent uses the same name
- Change it in the UI before connecting
- Change the default in `src/App.js` if you prefer

## Testing

To verify you're in the same room:
1. Check the participant list in your app - you should see the agent
2. Check your agent logs - it should show your participant joining
3. Try speaking - the agent should respond

## Troubleshooting

**Problem:** App connects but agent is not visible
- **Solution:** Check that room names match exactly (case-sensitive)

**Problem:** Token generation fails
- **Solution:** Verify roomName is being sent in the request body

**Problem:** Can't join room
- **Solution:** Check token has `roomJoin: true` in the grant

## Example Configuration

For a typical setup:

**Mobile App:**
- Room Name: `"agent-room"`
- Participant Name: `"user"`

**Token Server Request:**
```json
{
  "roomName": "agent-room",
  "participantName": "user"
}
```

**Token Server Response:**
```json
{
  "token": "eyJhbGc..." // JWT token with room grant
}
```

**Agent:**
- Joins room: `"agent-room"` (must match!)

When all three match, you'll have a successful connection! 🎉

