export const formatDistance = (km: number): string => {
  const miles = km * 0.621371;
  if (miles < 0.1) {
    return 'Nearby';
  }
  return `${miles.toFixed(1)} mi`;
};

export const formatDistanceKm = (km: number): string => {
  if (km < 1) {
    return `${Math.round(km * 1000)} m`;
  }
  return `${km.toFixed(1)} km`;
};
