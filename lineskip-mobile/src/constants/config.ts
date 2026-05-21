export const Config = {
  API_URL: __DEV__
    ? 'http://localhost:5000/api'
    : 'https://api.lineskip.app/api',

  SOCKET_URL: __DEV__
    ? 'http://localhost:5000'
    : 'https://api.lineskip.app',

  // Map defaults
  DEFAULT_LAT: 37.8044,
  DEFAULT_LNG: -122.2712,
  DEFAULT_ZOOM: 14,

  // Job settings
  DEFAULT_WAIT_MINUTES: 30,

  // Location
  LOCATION_UPDATE_INTERVAL_MS: 10000,   // 10 seconds
  CHECKIN_RADIUS_METERS: 200,

  // Timeouts
  API_TIMEOUT_MS: 15000,

  // Stripe
  STRIPE_PUBLISHABLE_KEY: 'pk_test_xxx',
} as const;
