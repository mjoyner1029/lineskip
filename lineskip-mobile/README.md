# LineSkip Mobile

React Native (Expo) mobile app for the LineSkip marketplace.

## Setup

```bash
cd lineskip-mobile
npm install
```

## Run

```bash
npx expo start
```

Scan the QR code with Expo Go on your phone.

## Structure

```
app/                    # Expo Router screens
  (auth)/               # Welcome, login, signup
  (tabs)/               # Home, activity, wallet, profile
  customer/             # Create request, payment, tracking, rate
  worker/               # Job detail, check-in, active job

src/
  components/           # Shared UI components
  constants/            # Colors, config
  features/             # Feature modules (auth, jobs, payments)
  services/             # API client, socket, location, notifications
  types/                # TypeScript interfaces
  utils/                # Formatting helpers
```

## Screens

### Customer Flow
1. Home → Create Request → Payment → Tracking → Rate

### Worker Flow
1. Home (Job Feed) → Job Detail → Accept → Check-in → Active Job → Handoff

## Key Dependencies
- Expo SDK 52
- Expo Router (file-based navigation)
- Zustand (state management)
- Axios (API client)
- Socket.IO (real-time updates)
- react-native-maps (maps)
- expo-location (GPS)
- expo-image-picker (photo proof)
- expo-notifications (push notifications)
