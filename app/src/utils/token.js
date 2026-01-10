/**
 * Token generation utility
 * 
 * Supports two methods:
 * 1. LiveKit Cloud Sandbox API (recommended for development/testing)
 * 2. Custom backend token server (required for production)
 */

/**
 * Generate a LiveKit access token using LiveKit Cloud Sandbox API
 * This is for development/testing only. For production, use your own backend.
 * 
 * @param {string} sandboxId - Your LiveKit Cloud sandbox ID (e.g., "defom-ai-1pym8e")
 * @param {string} roomName - Name of the room to join (optional, will generate random if omitted)
 * @param {string} participantName - Identity of the participant (optional, will generate random if omitted)
 * @returns {Promise<{token: string, serverUrl: string, roomName: string, participantName: string}>}
 */
export async function getAccessTokenFromSandbox(sandboxId, roomName, participantName) {
  try {
    const body = {};
    if (roomName) body.room_name = roomName;
    if (participantName) body.participant_name = participantName;

    const response = await fetch('https://cloud-api.livekit.io/api/sandbox/connection-details', {
      method: 'POST',
      headers: {
        'X-Sandbox-ID': sandboxId,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`Token generation failed: ${response.statusText} - ${errorText}`);
    }

    const data = await response.json();
    return {
      token: data.participantToken,
      serverUrl: data.serverUrl,
      roomName: data.roomName,
      participantName: data.participantName,
    };
  } catch (error) {
    console.error('Sandbox token generation error:', error);
    throw new Error(`Failed to generate token from LiveKit Cloud: ${error.message}`);
  }
}

/**
 * Generate a LiveKit access token by calling your custom backend API
 * Use this method for production environments.
 * 
 * @param {string} backendURL - URL of your backend token server
 * @param {string} roomName - Name of the room to join
 * @param {string} participantName - Identity/name of the participant
 * @returns {Promise<string>} - JWT access token
 */
export async function getAccessTokenFromBackend(backendURL, roomName, participantName) {
  try {
    const response = await fetch(`${backendURL}/api/token`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        roomName,
        participantName,
      }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`Token generation failed: ${response.statusText} - ${errorText}`);
    }

    const data = await response.json();
    return data.token;
  } catch (error) {
    console.error('Backend token generation error:', error);
    throw new Error(
      `Failed to generate token from backend server.\n\n` +
      `Backend URL: ${backendURL}/api/token\n` +
      `Error: ${error.message}`
    );
  }
}

/**
 * Example backend endpoint implementation (Node.js with Express):
 * 
 * const express = require('express');
 * const { AccessToken, VideoGrant } = require('livekit-server-sdk');
 * const app = express();
 * 
 * app.use(express.json());
 * 
 * app.post('/api/token', async (req, res) => {
 *   try {
 *     const { roomName, participantName } = req.body;
 *     
 *     // Validate input
 *     if (!roomName || !participantName) {
 *       return res.status(400).json({ error: 'roomName and participantName are required' });
 *     }
 *     
 *     // Get credentials from environment variables (NEVER hardcode)
 *     const apiKey = process.env.LIVEKIT_API_KEY;
 *     const apiSecret = process.env.LIVEKIT_API_SECRET;
 *     
 *     if (!apiKey || !apiSecret) {
 *       return res.status(500).json({ error: 'Server configuration error' });
 *     }
 *     
 *     // Create access token
 *     const at = new AccessToken(apiKey, apiSecret, {
 *       identity: participantName,
 *       name: participantName, // Optional: human-readable name
 *     });
 *     
 *     // Grant video permissions
 *     const videoGrant = {
 *       room: roomName,
 *       roomJoin: true,
 *       canPublish: true,
 *       canSubscribe: true,
 *       canPublishData: true,
 *     };
 *     
 *     at.addGrant(videoGrant);
 *     
 *     // Generate JWT token (valid for 6 hours)
 *     const token = await at.toJwt();
 *     
 *     res.json({ token });
 *   } catch (error) {
 *     console.error('Error generating token:', error);
 *     res.status(500).json({ error: 'Failed to generate token' });
 *   }
 * });
 * 
 * const PORT = process.env.PORT || 3000;
 * app.listen(PORT, () => {
 *   console.log(`Token server running on port ${PORT}`);
 * });
 * 
 * Example backend endpoint implementation (Python with FastAPI):
 * 
 * from fastapi import FastAPI, HTTPException
 * from livekit import api
 * import os
 * 
 * app = FastAPI()
 * 
 * @app.post("/api/token")
 * async def create_token(room_name: str, participant_name: str):
 *     try:
 *         token = api.AccessToken(
 *             os.getenv("LIVEKIT_API_KEY"),
 *             os.getenv("LIVEKIT_API_SECRET")
 *         ).with_identity(participant_name) \
 *          .with_name(participant_name) \
 *          .with_grants(api.VideoGrants(
 *              room_join=True,
 *              room=room_name,
 *          )).to_jwt()
 *         
 *         return {"token": token}
 *     except Exception as e:
 *         raise HTTPException(status_code=500, detail=str(e))
 */
