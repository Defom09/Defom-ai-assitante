"""
Example Backend Token Server for LiveKit (Python/FastAPI)

This is an example Python/FastAPI server that generates LiveKit access tokens.
Run this server separately and update the BACKEND_URL in your React Native app.

Installation:
    pip install fastapi uvicorn livekit python-dotenv

Usage:
    uvicorn backend-token-server-example:app --reload --port 3000

Environment Variables (.env file):
    LIVEKIT_API_KEY=your_api_key
    LIVEKIT_API_SECRET=your_api_secret
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from livekit import api
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="LiveKit Token Server")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust as needed for your setup
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TokenRequest(BaseModel):
    roomName: str
    participantName: str


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/api/token")
async def create_token(request: TokenRequest):
    """
    Generate a LiveKit access token.
    
    IMPORTANT: The roomName in the token grant determines which room the participant can join.
    This room name MUST match the room your LiveKit agent is using, otherwise they won't connect.
    """
    try:
        print(f"Generating token for participant '{request.participantName}' to join room '{request.roomName}'")
        
        # Get credentials from environment variables
        api_key = os.getenv("LIVEKIT_API_KEY")
        api_secret = os.getenv("LIVEKIT_API_SECRET")

        if not api_key or not api_secret:
            raise HTTPException(
                status_code=500,
                detail="Server configuration error: Missing API credentials"
            )

        # Create access token
        # The 'room' field in VideoGrants specifies which room the token grants access to.
        # The participant will ONLY be able to join this specific room.
        # IMPORTANT: This must match the room name your agent is using!
        token = (
            api.AccessToken(api_key, api_secret)
            .with_identity(request.participantName)
            .with_name(request.participantName)
            .with_grants(
                api.VideoGrants(
                    room_join=True,  # Allow joining the room
                    room=request.roomName,  # Must match agent's room name
                )
            )
            .to_jwt()
        )

        print(f"Token generated for {request.participantName} in room {request.roomName}")

        return {"token": token}
    except Exception as e:
        print(f"Error generating token: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate token: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)

