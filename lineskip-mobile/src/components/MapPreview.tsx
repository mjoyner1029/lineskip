import React from 'react';
import { View, StyleSheet, Dimensions } from 'react-native';
import MapView, { Marker, PROVIDER_GOOGLE } from 'react-native-maps';
import { Colors } from '../constants/colors';

interface MapPreviewProps {
  lat: number;
  lng: number;
  title?: string;
  height?: number;
  showMarker?: boolean;
  workerLat?: number;
  workerLng?: number;
}

export const MapPreview: React.FC<MapPreviewProps> = ({
  lat,
  lng,
  title,
  height = 180,
  showMarker = true,
  workerLat,
  workerLng,
}) => {
  return (
    <View style={[styles.container, { height }]}>
      <MapView
        style={styles.map}
        initialRegion={{
          latitude: lat,
          longitude: lng,
          latitudeDelta: 0.01,
          longitudeDelta: 0.01,
        }}
        scrollEnabled={false}
        zoomEnabled={false}
        pitchEnabled={false}
        rotateEnabled={false}
      >
        {showMarker && (
          <Marker
            coordinate={{ latitude: lat, longitude: lng }}
            title={title || 'Job location'}
            pinColor={Colors.accent}
          />
        )}
        {workerLat != null && workerLng != null && (
          <Marker
            coordinate={{ latitude: workerLat, longitude: workerLng }}
            title="Worker"
            pinColor={Colors.primary}
          />
        )}
      </MapView>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    borderRadius: 12,
    overflow: 'hidden',
    backgroundColor: Colors.borderLight,
  },
  map: {
    width: '100%',
    height: '100%',
  },
});
