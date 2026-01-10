import { registerGlobals } from '@livekit/react-native';
import { AppRegistry } from 'react-native';
import App from './src/App';
import { name as appName } from './app.json';

// Register LiveKit globals before app initialization
registerGlobals();

AppRegistry.registerComponent(appName, () => App);

