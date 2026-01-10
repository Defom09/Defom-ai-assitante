/**
 * Example Backend Token Server for LiveKit
 * 
 * This is an example Node.js/Express server that generates LiveKit access tokens.
 * Run this server separately and update the BACKEND_URL in your React Native app.
 * 
 * Installation:
 *   npm install express livekit-server-sdk dotenv
 * 
 * Usage:
 *   node backend-token-server-example.js
 * 
 * Environment Variables (.env file):
 *   LIVEKIT_API_KEY=your_api_key
 *   LIVEKIT_API_SECRET=your_api_secret
 *   PORT=3000
 */

const express = require('express');
const { AccessToken, VideoGrant } = require('livekit-server-sdk');
require('dotenv').config();

const app = express();
app.use(express.json());

// CORS middleware (adjust as needed for your setup)
app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Headers', 'Content-Type');
  res.header('Access-Control-Allow-Methods', 'POST, OPTIONS');
  if (req.method === 'OPTIONS') {
    return res.sendStatus(200);
  }
  next();
});

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

// Token generation endpoint
// IMPORTANT: The roomName in the token grant determines which room the participant can join.
// This room name MUST match the room your LiveKit agent is using, otherwise they won't connect.
app.post('/api/token', async (req, res) => {
  try {
    const { roomName, participantName } = req.body;
    
    // Validate input
    if (!roomName || !participantName) {
      return res.status(400).json({ 
        error: 'roomName and participantName are required' 
      });
    }
    
    console.log(`Generating token for participant "${participantName}" to join room "${roomName}"`);
    
    // Get credentials from environment variables
    const apiKey = process.env.LIVEKIT_API_KEY;
    const apiSecret = process.env.LIVEKIT_API_SECRET;
    
    if (!apiKey || !apiSecret) {
      console.error('Missing LIVEKIT_API_KEY or LIVEKIT_API_SECRET in environment variables');
      return res.status(500).json({ 
        error: 'Server configuration error: Missing API credentials' 
      });
    }
    
    // Create access token
    const at = new AccessToken(apiKey, apiSecret, {
      identity: participantName,
      name: participantName, // Optional: human-readable name
    });
    
    // Grant video permissions
    // The 'room' field in videoGrant specifies which room the token grants access to.
    // The participant will ONLY be able to join this specific room.
    const videoGrant = {
      room: roomName,  // This must match the room name your agent is using
      roomJoin: true,   // Allow joining the room
      canPublish: true, // Allow publishing audio/video
      canSubscribe: true, // Allow subscribing to other participants' tracks
      canPublishData: true, // Allow sending data messages
    };
    
    at.addGrant(videoGrant);
    
    // Generate JWT token (valid for 6 hours)
    const token = await at.toJwt();
    
    console.log(`Token generated for ${participantName} in room ${roomName}`);
    
    res.json({ token });
  } catch (error) {
    console.error('Error generating token:', error);
    res.status(500).json({ error: 'Failed to generate token', details: error.message });
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`LiveKit Token Server running on port ${PORT}`);
  console.log(`Health check: http://localhost:${PORT}/health`);
  console.log(`Token endpoint: http://localhost:${PORT}/api/token`);
});

