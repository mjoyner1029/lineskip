import React, { useState } from 'react';
import { View, Text, StyleSheet, Alert } from 'react-native';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { Colors } from '../../../src/constants/colors';
import { Button } from '../../../src/components/Button';
import { PhotoUploader } from '../../../src/components/PhotoUploader';
import { Input } from '../../../src/components/Input';
import { useJobsStore } from '../../../src/features/jobs/store';
import { getCurrentLocation } from '../../../src/services/location';

export default function CheckinScreen() {
  const { jobId } = useLocalSearchParams<{ jobId: string }>();
  const router = useRouter();
  const { checkin } = useJobsStore();

  const [photo, setPhoto] = useState<string | null>(null);
  const [note, setNote] = useState('');
  const [loading, setLoading] = useState(false);

  const id = parseInt(jobId!);

  const handleCheckin = async () => {
    setLoading(true);
    try {
      const loc = await getCurrentLocation();
      if (!loc) {
        Alert.alert('Location required', 'Please enable location services.');
        return;
      }

      // For MVP, pass photo URI as URL (in production, upload to S3 first)
      await checkin(id, loc.lat, loc.lng, photo || undefined);
      router.back();
    } catch (error: any) {
      const msg = error.response?.data?.message || 'Check-in failed';
      Alert.alert('Check-in Failed', msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <View style={styles.content}>
        <View style={styles.header}>
          <Ionicons name="location" size={36} color={Colors.primary} />
          <Text style={styles.title}>Check In</Text>
          <Text style={styles.subtitle}>
            Confirm you've arrived at the location
          </Text>
        </View>

        <View style={styles.gpsNote}>
          <Ionicons name="navigate" size={18} color={Colors.success} />
          <Text style={styles.gpsText}>
            GPS will verify you're at the job location
          </Text>
        </View>

        <PhotoUploader
          photoUri={photo}
          onPhotoSelected={setPhoto}
          label="Photo Proof (required for verification)"
        />

        <Input
          label="Note (optional)"
          placeholder="e.g. In line near entrance, about 20 people ahead"
          value={note}
          onChangeText={setNote}
          multiline
          numberOfLines={2}
          style={{ height: 60, textAlignVertical: 'top' }}
        />

        <View style={styles.spacer} />

        <Button
          title="Confirm Check-In"
          onPress={handleCheckin}
          loading={loading}
          size="lg"
          disabled={!photo}
        />

        <Text style={styles.hint}>
          You must be within 200m of the job location
        </Text>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.white,
  },
  content: {
    flex: 1,
    paddingHorizontal: 24,
    paddingTop: 16,
  },
  header: {
    alignItems: 'center',
    marginBottom: 24,
    gap: 8,
  },
  title: {
    fontSize: 24,
    fontWeight: '800',
    color: Colors.textPrimary,
  },
  subtitle: {
    fontSize: 15,
    color: Colors.textSecondary,
    textAlign: 'center',
  },
  gpsNote: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: Colors.successLight,
    borderRadius: 10,
    padding: 12,
    marginBottom: 20,
  },
  gpsText: {
    fontSize: 13,
    color: Colors.success,
    fontWeight: '500',
    flex: 1,
  },
  spacer: {
    flex: 1,
  },
  hint: {
    textAlign: 'center',
    fontSize: 12,
    color: Colors.textMuted,
    marginTop: 10,
    marginBottom: 24,
  },
});
