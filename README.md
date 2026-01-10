# LiveKit AI Agent - Full Stack Application

A complete full-stack AI voice assistant application built with React Native (frontend) and Python (backend). This application enables real-time voice and video interaction with an AI agent powered by Google Gemini, featuring memory capabilities, web search, email functionality, and Google Docs integration.

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Frontend Setup (React Native)](#frontend-setup-react-native)
- [Backend Setup (Python Agent)](#backend-setup-python-agent)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Deployment](#deployment)
- [Features](#features)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Troubleshooting](#troubleshooting)
- [Security Notes](#security-notes)
- [Contributing](#contributing)
- [Resources](#resources)
- [License](#license)

## 🎯 Overview

This project consists of two main components:

1. **Frontend** (`app/`): React Native mobile application for iOS and Android
   - Real-time voice/video communication via LiveKit
   - Room connection management
   - Participant tracking
   - Token-based authentication

2. **Backend** (`friday_jarvis2/`): Python-based LiveKit AI Agent
   - Google Gemini 2.5 Flash Realtime Model for AI interactions
   - Persistent memory using Mem0
   - Tool integrations (weather, web search, email, Google Docs)
   - Noise cancellation and audio processing

## 🏗️ Architecture

```
┌─────────────────────┐
│   React Native App  │
│   (iOS/Android)     │
│                     │
│  - Connection UI    │
│  - Room Management  │
│  - Media Tracks     │
└──────────┬──────────┘
           │
           │ WebRTC + LiveKit Protocol
           │
           ▼
┌─────────────────────┐
│   LiveKit Server    │
│   (Cloud/Self-host) │
│                     │
│  - Room Routing     │
│  - Media Relay      │
│  - Token Validation │
└──────────┬──────────┘
           │
           │ Agent Connection
           │
           ▼
┌─────────────────────┐
│  Python AI Agent    │
│  (friday_jarvis2/)  │
│                     │
│  - Gemini Realtime  │
│  - Memory (Mem0)    │
│  - Tool Functions   │
└─────────────────────┘
```

### Communication Flow

1. **User connects** from React Native app to LiveKit server
2. **Token generation** via backend token server or LiveKit Cloud Sandbox
3. **Room joining** - User joins the specified room
4. **Agent connection** - Python agent connects to the same room
5. **Real-time interaction** - Voice/video streaming between user and agent
6. **AI processing** - Agent processes audio, generates responses using Gemini
7. **Memory storage** - Conversation is saved to Mem0 for future context

## 📦 Prerequisites

### General Requirements

- **Node.js** >= 18.x
- **Python** >= 3.11
- **LiveKit Server** (Cloud account or self-hosted instance)
- **LiveKit API Key and Secret**

### Frontend Requirements

- **React Native** development environment
  - For Android: Android Studio, JDK 11+
  - For iOS: Xcode 14+, CocoaPods, macOS only
- **Metro bundler** (included with React Native)

### Backend Requirements

- **Python** 3.11+
- **pip** (Python package manager)
- **Virtual environment** (recommended)

### Optional Services

- **Mem0 API** (for persistent memory) - Sign up at [mem0.ai](https://mem0.ai)
- **Google Cloud** credentials (for Google Docs integration)
- **Gmail App Password** (for email functionality)
- **OpenWeatherMap API** (for weather - currently using free service)

## 🚀 Frontend Setup (React Native)

### 1. Install Dependencies

```bash
cd app
npm install
```

### 2. Native Dependencies Setup

#### Android

1. Ensure Android Studio is installed with Android SDK
2. Set up Android emulator or connect a physical device
3. Configure environment variables:

```bash
# Windows
set ANDROID_HOME=C:\Users\<YourUsername>\AppData\Local\Android\Sdk
set PATH=%PATH%;%ANDROID_HOME%\platform-tools

# macOS/Linux
export ANDROID_HOME=$HOME/Library/Android/sdk
export PATH=$PATH:$ANDROID_HOME/platform-tools
```

4. Verify Android setup:
```bash
adb devices
```

#### iOS (macOS only)

1. Install Xcode from App Store
2. Install CocoaPods:
```bash
sudo gem install cocoapods
```

3. Install iOS dependencies:
```bash
cd ios
pod install
cd ..
```

### 3. Configuration

Create a `.env` file in the `app/` directory (optional):

```env
LIVEKIT_URL=wss://your-livekit-server.com
LIVEKIT_API_KEY=your_api_key
LIVEKIT_API_SECRET=your_api_secret
SANDBOX_ID=your_sandbox_id
```

### 4. Update Package Names (Optional)

If using as a template, update package names:

- **Android**: `android/app/src/main/java/com/livekitagentapp/`
- **iOS**: Update `ios/LiveKitAgentApp/Info.plist` and bundle identifier

## 🐍 Backend Setup (Python Agent)

### 1. Create Virtual Environment

```bash
cd friday_jarvis2
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the `friday_jarvis2/` directory:

```env
# LiveKit Configuration
LIVEKIT_URL=wss://your-livekit-server.com
LIVEKIT_API_KEY=your_api_key
LIVEKIT_API_SECRET=your_api_secret

# Mem0 Configuration (for memory)
MEM0_API_KEY=your_mem0_api_key

# Google Cloud (for Google Docs)
GOOGLE_APPLICATION_CREDENTIALS=path/to/service_account.json

# Gmail (for email functionality)
GMAIL_USER=your-email@gmail.com
GMAIL_APP_PASSWORD=your_app_password

# OpenAI (if using OpenAI models)
OPENAI_API_KEY=your_openai_key

# Agent Configuration
AGENT_NAME=defom
ROOM_NAME=agent-room
```

### 4. Google Cloud Setup (for Google Docs)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Google Docs API
4. Create a service account and download JSON key
5. Save the JSON file and set `GOOGLE_APPLICATION_CREDENTIALS` path

### 5. Gmail Setup (for Email)

1. Enable 2-Factor Authentication on your Google account
2. Generate an App Password:
   - Go to Google Account → Security → App passwords
   - Create app password for "Mail"
   - Use this password in `GMAIL_APP_PASSWORD`

### 6. Configure LiveKit Agent

Update `livekit.toml`:

```toml
[project]
  subdomain = "your-livekit-subdomain"

[agent]
  id = "your-agent-id"
```

## ⚙️ Configuration

### Token Generation Methods

The application supports two methods for generating LiveKit access tokens:

#### Method 1: LiveKit Cloud Sandbox (Development)

**Recommended for development and testing**

- configure with Sandbox ID
- Tokens valid for 15 minutes
- No backend server required
- Automatic room and participant name generation

#### Method 2: Custom Backend Token Server (Production)

**Required for production environments**

**Node.js Example** (see `backend-token-server-example.js`):

```bash
cd app
npm install express livekit-server-sdk dotenv
node backend-token-server-example.js
```

**Python Example** (FastAPI):

```python
from fastapi import FastAPI, HTTPException
from livekit import api
import os

app = FastAPI()

@app.post("/api/token")
async def create_token(room_name: str, participant_name: str):
    try:
        token = api.AccessToken(
            os.getenv("LIVEKIT_API_KEY"),
            os.getenv("LIVEKIT_API_SECRET")
        ).with_identity(participant_name) \
         .with_name(participant_name) \
         .with_grants(api.VideoGrants(
             room_join=True,
             room=room_name,
         )).to_jwt()
        
        return {"token": token}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Room Name Configuration

**IMPORTANT**: The room name must match between:
- Frontend connection (`roomName` in App.js)
- Backend agent configuration (`ROOM_NAME` in agent.py or livekit.toml)
- Token server room grant

Default room name: `agent-room`

## 🏃 Running the Application

### Start Backend Agent

```bash
cd friday_jarvis2
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run with livekit agents CLI
livekit-agents dev agent.py

# Or run directly
python agent.py
```

### Start Token Server (if using custom backend)

```bash
cd app
node backend-token-server-example.js
```

Server will run on `http://localhost:3000` by default.

### Start Frontend

#### Android

```bash
cd app
npm run android
```

#### iOS (macOS only)

```bash
cd app
npm run ios
```

#### Development Server

Start Metro bundler separately:

```bash
cd app
npm start
```

### Running on Physical Device

#### Android

1. Enable USB Debugging on your device
2. Connect via USB
3. Run `adb devices` to verify connection
4. Use your computer's IP address instead of `localhost` for backend URL
   - Find IP: `ipconfig` (Windows) or `ifconfig` (macOS/Linux)
   - Example: `http://192.168.1.100:3000`

See `PHYSICAL_DEVICE_SETUP.md` for detailed instructions.

## 🚢 Deployment

### Frontend Deployment

#### Android (Production Build)

```bash
cd app/android
./gradlew assembleRelease

# APK location
# app/android/app/build/outputs/apk/release/app-release.apk
```

#### iOS (Production Build)

```bash
cd app/ios
xcodebuild -workspace LiveKitAgentApp.xcworkspace \
  -scheme LiveKitAgentApp \
  -configuration Release \
  -archivePath build/LiveKitAgentApp.xcarchive archive
```

### Backend Deployment

#### Docker

```bash
cd friday_jarvis2
docker build -t livekit-agent .
docker run -p 8080:8080 --env-file .env livekit-agent
```

#### LiveKit Cloud

Deploy agent to LiveKit Cloud:

```bash
livekit-agents deploy agent.py
```

#### Self-hosted

1. Set up LiveKit server (see [LiveKit docs](https://docs.livekit.io/))
2. Configure agent with server URL
3. Run agent as a service (systemd, Docker, etc.)

## ✨ Features

### Frontend Features

- ✅ Real-time voice and video communication
- ✅ Room connection management
- ✅ Participant tracking and display
- ✅ Audio session management
- ✅ Token-based authentication
- ✅ Support for LiveKit Cloud Sandbox
- ✅ Support for custom backend token servers
- ✅ Cross-platform (iOS and Android)

### Backend Features

- ✅ **AI Agent**: Google Gemini 2.5 Flash Realtime Model
- ✅ **Memory System**: Persistent conversation memory via Mem0
- ✅ **Web Search**: DuckDuckGo integration for real-time information
- ✅ **Weather**: Current weather lookup for any city
- ✅ **Email**: Send emails via Gmail SMTP
- ✅ **Google Docs**: Create, read, update, and search documents
- ✅ **Noise Cancellation**: Enhanced audio quality with BVC noise cancellation
- ✅ **Smart Memory Filtering**: Only saves important conversations
- ✅ **Test Chat Mode**: Conversations can be excluded from memory
- ✅ **Voice Activity Detection**: Automatic speech detection

### Agent Capabilities

The AI agent can:
- Have natural voice conversations
- Remember past interactions and context
- Search the web for current information
- Check weather for any city
- Send emails (with user confirmation)
- Create and manage Google Docs
- Ask for confirmation before performing actions
- Use context from previous conversations

## 📁 Project Structure

```
.
├── app/                          # React Native Frontend
│   ├── android/                  # Android native code
│   │   ├── app/
│   │   │   └── src/main/
│   │   │       ├── java/com/livekitagentapp/
│   │   │       │   ├── MainActivity.java
│   │   │       │   └── MainApplication.java
│   │   │       └── res/          # Android resources
│   │   └── build.gradle          # Android build config
│   ├── ios/                      # iOS native code
│   │   └── LiveKitAgentApp/
│   │       ├── AppDelegate.m
│   │       └── Info.plist
│   ├── src/
│   │   ├── App.js                # Main app component
│   │   └── utils/
│   │       └── token.js          # Token generation utilities
│   ├── index.js                  # Entry point
│   ├── package.json              # Frontend dependencies
│   ├── metro.config.js           # Metro bundler config
│   ├── backend-token-server-example.js  # Example token server
│   └── README.md                 # This file
│
├── friday_jarvis2/               # Python Backend Agent
│   ├── agent.py                  # Main agent entry point
│   ├── prompts.py                # AI prompts and instructions
│   ├── tools.py                  # Tool functions (weather, email, etc.)
│   ├── livekit.toml              # LiveKit agent configuration
│   ├── requirements.txt          # Python dependencies
│   ├── Dockerfile                # Docker configuration
│   ├── service_account.json      # Google Cloud credentials (gitignored)
│   └── .env                      # Environment variables (gitignored)
│
└── README.md                     # Root README (if exists)
```

## 📚 API Documentation

### Frontend Token API

#### `getAccessTokenFromSandbox(sandboxId, roomName?, participantName?)`

Generate token using LiveKit Cloud Sandbox API.

**Parameters:**
- `sandboxId` (string): LiveKit Cloud sandbox ID
- `roomName` (string, optional): Room name (generates random if omitted)
- `participantName` (string, optional): Participant identity (generates random if omitted)

**Returns:**
```javascript
{
  token: string,
  serverUrl: string,
  roomName: string,
  participantName: string
}
```

#### `getAccessTokenFromBackend(backendURL, roomName, participantName)`

Generate token via custom backend server.

**Parameters:**
- `backendURL` (string): Backend server URL (e.g., `http://localhost:3000`)
- `roomName` (string): Room name to join
- `participantName` (string): Participant identity

**Returns:** `string` (JWT token)

### Backend Token Server API

#### `POST /api/token`

Generate LiveKit access token.

**Request Body:**
```json
{
  "roomName": "agent-room",
  "participantName": "user"
}
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### `GET /health`

Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

### Backend Agent Tools

The agent exposes the following tools:

- `get_weather(city: str)`: Get weather for a city
- `search_web(query: str)`: Search the web using DuckDuckGo
- `send_email(to_email: str, subject: str, message: str, cc_email?: str)`: Send email
- `create_google_doc(title: str, initial_content?: str)`: Create a Google Doc
- `read_google_doc(doc_id: str)`: Read a Google Doc
- `append_to_google_doc(doc_id: str, content: str)`: Add content to a Google Doc
- `search_google_docs(query: str)`: Search for Google Docs
- `search_memory(query: str)`: Search conversation memory

## 🔧 Troubleshooting

### Frontend Issues

#### "Token generation failed"

- **Sandbox method**: Verify sandbox ID is correct
- **Backend method**: 
  - Ensure token server is running
  - Check backend URL is correct (use IP address for physical devices)
  - Verify `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` are set

#### "Cannot connect to room"

- Verify room name matches between frontend and backend
- Check LiveKit server URL is correct
- Ensure agent is running and connected to the same room
- Check network connectivity

#### Android Build Errors

```bash
cd android
./gradlew clean
cd ..
npm run android
```

#### iOS Build Errors

```bash
cd ios
pod deintegrate
pod install
cd ..
npm run ios
```

#### Metro Bundler Issues

```bash
npm start -- --reset-cache
```

### Backend Issues

#### Agent not connecting to room

- Verify `ROOM_NAME` matches frontend
- Check `LIVEKIT_URL`, `LIVEKIT_API_KEY`, and `LIVEKIT_API_SECRET`
- Ensure LiveKit server is accessible
- Check agent logs for errors

#### Memory not working

- Verify `MEM0_API_KEY` is set correctly
- Check Mem0 API status
- Review agent logs for memory-related errors

#### Google Docs errors

- Verify `GOOGLE_APPLICATION_CREDENTIALS` points to valid service account JSON
- Ensure Google Docs API is enabled in Google Cloud Console
- Check service account has proper permissions

#### Email sending fails

- Verify `GMAIL_USER` and `GMAIL_APP_PASSWORD` are set
- Ensure App Password (not regular password) is used
- Check 2FA is enabled on Gmail account

### Audio/Video Issues

#### No audio

- Check device permissions (microphone access)
- Verify audio session is started (automatic in app)
- Check device volume settings
- Review LiveKit server logs

#### No video

- Check camera permissions
- Verify video is enabled in room connection
- Ensure video tracks are published
- Check device camera is not in use by another app

### Network Issues

#### Connection timeout

- Check firewall settings
- Verify LiveKit server is accessible
- For physical devices, ensure phone and computer are on same network
- Use IP address instead of `localhost` for backend URL

## 🔒 Security Notes

### Critical Security Practices

1. **Never expose API secrets in client-side code**
   - Always generate tokens on backend server
   - Use environment variables for all secrets
   - Add `.env` to `.gitignore`

2. **Use HTTPS/WSS for all connections**
   - Never use HTTP/WS in production
   - Configure SSL certificates for self-hosted servers

3. **Implement proper authentication**
   - Add user authentication to token server
   - Validate user identity before token generation
   - Implement rate limiting

4. **Secure environment variables**
   - Never commit `.env` files
   - Use secrets management (AWS Secrets Manager, etc.)
   - Rotate API keys regularly

5. **Network security**
   - Use firewall rules to restrict access
   - Implement CORS policies
   - Use VPN for internal communications

### Token Security

- Tokens are JWT-based and signed with API secret
- Default token expiry: 6 hours
- Tokens are room-specific and cannot be reused across rooms
- Implement token refresh for long sessions

### Best Practices

- Run agent in isolated environment (Docker, VM)
- Monitor agent logs for suspicious activity
- Implement rate limiting on token endpoint
- Use different API keys for development and production
- Regularly update dependencies

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow existing code style
- Add comments for complex logic
- Update documentation for new features
- Write tests for new functionality
- Ensure backward compatibility

## 📖 Resources

### Official Documentation

- [LiveKit Documentation](https://docs.livekit.io/)
- [LiveKit React Native SDK](https://github.com/livekit/react-native)
- [LiveKit Agents](https://docs.livekit.io/agents/)
- [React Native Documentation](https://reactnative.dev/)

### Useful Links

- [LiveKit Cloud](https://cloud.livekit.io/)
- [Mem0 Documentation](https://docs.mem0.ai/)
- [Google Gemini API](https://ai.google.dev/)
- [Google Docs API](https://developers.google.com/docs/api)

### Community

- [LiveKit Discord](https://livekit.io/discord)
- [LiveKit GitHub Discussions](https://github.com/livekit/livekit/discussions)

## 📄 License

MIT License - see LICENSE file for details

---

## 🎉 Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-app
   ```

2. **Set up backend**
   ```bash
   cd friday_jarvis2
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your credentials
   ```

3. **Set up frontend**
   ```bash
   cd ../app
   npm install
   ```

4. **Run backend agent**
   ```bash
   cd ../friday_jarvis2
   livekit-agents dev agent.py
   ```

5. **Run frontend**
   ```bash
   cd ../app
   npm run android  # or npm run ios
   ```

6. **Connect and chat!** 🚀

---

**Built with ❤️ using LiveKit, React Native, and Google Gemini**
