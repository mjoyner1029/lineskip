import { Stack } from 'expo-router';
import { Colors } from '../../src/constants/colors';

export default function CustomerLayout() {
  return (
    <Stack
      screenOptions={{
        headerShown: true,
        headerStyle: { backgroundColor: Colors.white },
        headerTintColor: Colors.textPrimary,
        headerBackTitle: 'Back',
        headerShadowVisible: false,
      }}
    />
  );
}
