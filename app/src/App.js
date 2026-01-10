import React, { useEffect, useState } from 'react';
import {
  StyleSheet,
  View,
  Text,
  TouchableOpacity,
  TextInput,
  Alert,
  ActivityIndicator,
} from 'react-native';
import {
  AudioSession,
  LiveKitRoom,
  useTracks,
  TrackReferenceOrPlaceholder,
  VideoTrack,
  isTrackReference,
  useRoom,
  useParticipants,
} from '@livekit/react-native';
import { Track } from 'livekit-client';
import { getAccessTokenFromSandbox, getAccessTokenFromBackend } from './utils/token';

// Default room name - can be changed in the UI
// IMPORTANT: This must match the room name your LiveKit agent is using
const DEFAULT_ROOM_NAME = 'agent-room';
const DEFAULT_PARTICIPANT_NAME = 'user';

export default function App() {
  const [wsURL, setWsURL] = useState('');
  const [token, setToken] = useState('');
  const [isConnected, setIsConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [useSandbox, setUseSandbox] = useState(true); // Use LiveKit Cloud Sandbox by default
  const [sandboxId, setSandboxId] = useState('defom-ai-1pym8e'); // Your sandbox ID
  const [livekitURL, setLivekitURL] = useState('');
  const [backendURL, setBackendURL] = useState('http://localhost:3000');
  const [roomName, setRoomName] = useState(DEFAULT_ROOM_NAME);
  const [participantName, setParticipantName] = useState(DEFAULT_PARTICIPANT_NAME);

  // Start the audio session
  useEffect(() => {
    const start = async () => {
      try {
        await AudioSession.startAudioSession();
      } catch (error) {
        console.error('Error starting audio session:', error);
      }
    };

    start();

    return () => {
      AudioSession.stopAudioSession();
    };
  }, []);

  const handleConnect = async () => {
    setIsLoading(true);
    try {
      let accessToken;
      let serverUrl;
      let finalRoomName = roomName;
      let finalParticipantName = participantName;

      if (useSandbox) {
        // Use LiveKit Cloud Sandbox API
        if (!sandboxId) {
          Alert.alert('Error', 'Please enter Sandbox ID');
          setIsLoading(false);
          return;
        }

        const result = await getAccessTokenFromSandbox(
          sandboxId,
          roomName || undefined, // Optional - will generate random if not provided
          participantName || undefined // Optional - will generate random if not provided
        );

        accessToken = result.token;
        serverUrl = result.serverUrl;
        finalRoomName = result.roomName; // Use the room name returned by the API
        finalParticipantName = result.participantName; // Use the participant name returned by the API
        
        console.log(`Connected to room "${finalRoomName}" as "${finalParticipantName}"`);
      } else {
        // Use custom backend server
        if (!backendURL) {
          Alert.alert('Error', 'Please enter Backend Token Server URL');
          setIsLoading(false);
          return;
        }

        if (!roomName) {
          Alert.alert('Error', 'Please enter Room Name');
          setIsLoading(false);
          return;
        }

        if (!participantName) {
          Alert.alert('Error', 'Please enter Participant Name');
          setIsLoading(false);
          return;
        }

        if (!livekitURL) {
          Alert.alert('Error', 'Please enter LiveKit Server URL');
          setIsLoading(false);
          return;
        }

        accessToken = await getAccessTokenFromBackend(backendURL, roomName, participantName);
        serverUrl = livekitURL;
      }
      
      setToken(accessToken);
      setWsURL(serverUrl);
      setIsConnected(true);
    } catch (error) {
      console.error('Error generating token:', error);
      Alert.alert('Error', `Failed to generate token: ${error.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDisconnect = () => {
    setToken('');
    setWsURL('');
    setIsConnected(false);
  };

  if (isConnected && token && wsURL) {
    return (
      <LiveKitRoom
        serverUrl={wsURL}
        token={token}
        connect={true}
        options={{
          adaptiveStream: { pixelDensity: 'screen' },
        }}
        audio={true}
        video={true}
      >
        <RoomView onDisconnect={handleDisconnect} />
      </LiveKitRoom>
    );
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>LiveKit AI Agent</Text>
        <Text style={styles.subtitle}>Connect to your AI assistant</Text>
      </View>

      <View style={styles.form}>
        <Text style={styles.label}>LiveKit Server URL</Text>
        <TextInput
          style={styles.input}
          placeholder="wss://app-alxp1dz5.livekit.cloud"
          value={livekitURL}
          onChangeText={setLivekitURL}
          autoCapitalize="none"
          editable={!isConnected}
        />

        <Text style={styles.label}>Room Name *</Text>
        <TextInput
          style={styles.input}
          placeholder="agent-room"
          value={roomName}
          onChangeText={setRoomName}
          autoCapitalize="none"
          editable={!isConnected}
        />
        <Text style={styles.hint}>
          IMPORTANT: Must match the room name your agent is using
        </Text>

        <Text style={styles.label}>Participant Name *</Text>
        <TextInput
          style={styles.input}
          placeholder="user"
          value={participantName}
          onChangeText={setParticipantName}
          autoCapitalize="none"
          editable={!isConnected}
        />
        <Text style={styles.hint}>
          Your unique identifier in the room
        </Text>

        <Text style={styles.label}>Backend Token Server URL *</Text>
        <TextInput
          style={styles.input}
          placeholder="http://localhost:3000 (or http://10.0.2.2:3000 for Android emulator)"
          value={backendURL}
          onChangeText={setBackendURL}
          autoCapitalize="none"
          editable={!isConnected}
        />
        <Text style={styles.hint}>
          Your backend server that generates LiveKit tokens. Must include room name in token.
        </Text>

        <Text style={styles.label}>API Key (Optional - for CLI token generation)</Text>
        <TextInput
          style={styles.input}
          placeholder="Only needed if backend doesn't have credentials"
          value={apiKey}
          onChangeText={setApiKey}
          secureTextEntry
          autoCapitalize="none"
          editable={!isConnected}
        />

        <Text style={styles.label}>API Secret (Optional - for CLI token generation)</Text>
        <TextInput
          style={styles.input}
          placeholder="Only needed if backend doesn't have credentials"
          value={apiSecret}
          onChangeText={setApiSecret}
          secureTextEntry
          autoCapitalize="none"
          editable={!isConnected}
        />

        <TouchableOpacity
          style={[styles.button, isLoading && styles.buttonDisabled]}
          onPress={handleConnect}
          disabled={isLoading || isConnected}
        >
          {isLoading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.buttonText}>Connect</Text>
          )}
        </TouchableOpacity>
      </View>
    </View>
  );
}

const RoomView = ({ onDisconnect }) => {
  const room = useRoom();
  const participants = useParticipants();
  const tracks = useTracks([Track.Source.Camera, Track.Source.Microphone], {
    onlySubscribed: false,
  });

  useEffect(() => {
    const handleRoomStateChange = (state) => {
      console.log('Room state changed:', state);
      if (state === 'disconnected') {
        onDisconnect();
      }
    };

    if (room) {
      room.on('disconnected', () => onDisconnect());
    }

    return () => {
      if (room) {
        room.off('disconnected', onDisconnect);
      }
    };
  }, [room, onDisconnect]);

  return (
    <View style={styles.roomContainer}>
      <View style={styles.roomHeader}>
        <Text style={styles.roomTitle}>
          Room: {room?.name || 'Connecting...'}
        </Text>
        <TouchableOpacity
          style={styles.disconnectButton}
          onPress={onDisconnect}
        >
          <Text style={styles.disconnectButtonText}>Disconnect</Text>
        </TouchableOpacity>
      </View>

      <View style={styles.participantsContainer}>
        {participants.length === 0 ? (
          <View style={styles.emptyState}>
            <Text style={styles.emptyStateText}>
              Waiting for participants...
            </Text>
          </View>
        ) : (
          participants.map((participant) => (
            <View key={participant.identity} style={styles.participantCard}>
              <Text style={styles.participantName}>
                {participant.name || participant.identity}
              </Text>
              <Text style={styles.participantMeta}>
                {participant.isSpeaking ? '🗣️ Speaking' : '🔇 Silent'}
              </Text>
            </View>
          ))
        )}
      </View>

      <View style={styles.tracksContainer}>
        {tracks
          .filter((track) => isTrackReference(track))
          .map((trackRef, index) => (
            <VideoTrack
              key={index}
              trackRef={trackRef}
              style={styles.videoTrack}
            />
          ))}
      </View>

      {tracks.length === 0 && (
        <View style={styles.emptyState}>
          <Text style={styles.emptyStateText}>No video tracks available</Text>
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
    paddingTop: 60,
  },
  header: {
    padding: 20,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#e0e0e0',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    color: '#666',
  },
  form: {
    padding: 20,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
    marginBottom: 8,
    marginTop: 16,
  },
  input: {
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    color: '#333',
  },
  hint: {
    fontSize: 12,
    color: '#666',
    marginTop: 4,
    marginBottom: 8,
    fontStyle: 'italic',
  },
  toggleContainer: {
    flexDirection: 'row',
    marginBottom: 20,
    backgroundColor: '#f0f0f0',
    borderRadius: 8,
    padding: 4,
  },
  toggleOption: {
    flex: 1,
    padding: 12,
    borderRadius: 6,
    alignItems: 'center',
  },
  toggleOptionActive: {
    backgroundColor: '#007AFF',
  },
  toggleText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#666',
  },
  toggleTextActive: {
    color: '#fff',
  },
  button: {
    backgroundColor: '#007AFF',
    borderRadius: 8,
    padding: 16,
    alignItems: 'center',
    marginTop: 24,
  },
  buttonDisabled: {
    backgroundColor: '#ccc',
  },
  buttonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
  },
  roomContainer: {
    flex: 1,
    backgroundColor: '#000',
  },
  roomHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    backgroundColor: '#1a1a1a',
    paddingTop: 50,
  },
  roomTitle: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
  },
  disconnectButton: {
    backgroundColor: '#ff3b30',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 8,
  },
  disconnectButtonText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '600',
  },
  participantsContainer: {
    padding: 16,
  },
  participantCard: {
    backgroundColor: '#2a2a2a',
    padding: 12,
    borderRadius: 8,
    marginBottom: 8,
  },
  participantName: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 4,
  },
  participantMeta: {
    color: '#aaa',
    fontSize: 14,
  },
  tracksContainer: {
    flex: 1,
    padding: 16,
  },
  videoTrack: {
    flex: 1,
    borderRadius: 8,
    overflow: 'hidden',
    marginBottom: 16,
  },
  emptyState: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  emptyStateText: {
    color: '#888',
    fontSize: 16,
  },
});

