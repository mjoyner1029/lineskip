export const Colors = {
  // Primary brand
  primary: '#4F46E5',       // Indigo
  primaryDark: '#3730A3',
  primaryLight: '#818CF8',

  // Secondary
  secondary: '#1A1A2E',     // Dark navy
  secondaryLight: '#16213E',

  // Accent
  accent: '#E94560',        // Coral red
  accentLight: '#FF6B6B',

  // Success / Warning / Error
  success: '#10B981',
  successLight: '#D1FAE5',
  warning: '#F59E0B',
  warningLight: '#FEF3C7',
  error: '#EF4444',
  errorLight: '#FEE2E2',

  // Neutrals
  white: '#FFFFFF',
  background: '#F8FAFC',
  surface: '#FFFFFF',
  border: '#E2E8F0',
  borderLight: '#F1F5F9',
  textPrimary: '#1E293B',
  textSecondary: '#64748B',
  textMuted: '#94A3B8',
  textInverse: '#FFFFFF',

  // Map
  mapMarker: '#4F46E5',
  mapRoute: '#818CF8',

  // Status colors
  statusOpen: '#3B82F6',
  statusAccepted: '#8B5CF6',
  statusEnRoute: '#F59E0B',
  statusCheckedIn: '#10B981',
  statusInLine: '#10B981',
  statusHandoffReady: '#E94560',
  statusCompleted: '#6B7280',
  statusCancelled: '#EF4444',
} as const;

export type ColorKey = keyof typeof Colors;
