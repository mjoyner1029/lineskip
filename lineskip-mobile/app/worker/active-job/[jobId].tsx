import React, { useEffect, useState, useCallback } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  RefreshControl,
} from 'react-native';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { Colors } from '../../../src/constants/colors';
import { Button } from '../../../src/components/Button';
import { StatusBadge } from '../../../src/components/StatusBadge';
import { MapPreview } from '../../../src/components/MapPreview';
import { PhotoUploader } from '../../../src/components/PhotoUploader';
import { LoadingOverlay } from '../../../src/components/LoadingOverlay';
import { useJobsStore } from '../../../src/features/jobs/store';
import { useAuthStore } from '../../../src/features/auth/store';
import { formatCentsShort } from '../../../src/utils/currency';
import { formatTimeAgo } from '../../../src/utils/time';
import { connectSocket, joinJobRoom, leaveJobRoom, emitWorkerLocation } from '../../../src/services/socket';
import { getCurrentLocation, watchLocation } from '../../../src/services/location';

const QUICK_UPDATES = [
  { label: "I'm in line", note: "I'm in line" },
  { label: 'Line moving slowly', note: 'Line is moving slowly' },
  { label: 'Near the front', note: "I'm near the front of the line" },
  { label: 'Almost ready', note: 'Almost ready for handoff' },
];

export default function ActiveJobScreen() {
  const { jobId } = useLocalSearchParams<{ jobId: string }>();
  const router = useRouter();
  const { user } = useAuthStore();
  const {
    activeJob,
    jobUpdates,
    isLoadingJob,
    fetchJob,
    fetchUpdates,
    sendUpdate,
    markHandoffReady,
    cancelJob,
  } = useJobsStore();

  const [refreshing, setRefreshing] = useState(false);
  const [photo, setPhoto] = useState<string | null>(null);
  const [sendingUpdate, setSendingUpdate] = useState(false);

  const id = parseInt(jobId!);

  const loadData = useCallback(async () => {
    await Promise.all([fetchJob(id), fetchUpdates(id)]);
  }, [id]);

  useEffect(() => {
    loadData();

    // Setup socket and location tracking
    let locationSub: any;

    (async () => {
      try {
        await connectSocket();
        joinJobRoom(id);

        // Watch location and broadcast
        locationSub = await watchLocation((loc) => {
          emitWorkerLocation(id, loc.lat, loc.lng);
        }, 10000);
      } catch {}
    })();

    return () => {
      leaveJobRoom(id);
      if (locationSub) locationSub.remove();
    };
  }, [id]);

  const onRefresh = async () => {
    setRefreshing(true);
    await loadData();
    setRefreshing(false);
  };

  const handleQuickUpdate = async (note: string) => {
    setSendingUpdate(true);
    try {
      const loc = await getCurrentLocation();
      await sendUpdate(
        id,
        'progress',
        note,
        undefined,
      );
    } catch {
      Alert.alert('Error', 'Failed to send update');
    } finally {
      setSendingUpdate(false);
    }
  };

  const handlePhotoUpdate = async () => {
    if (!photo) return;
    setSendingUpdate(true);
    try {
      await sendUpdate(id, 'photo', 'Photo update', photo);
      setPhoto(null);
    } catch {
      Alert.alert('Error', 'Failed to upload photo');
    } finally {
      setSendingUpdate(false);
    }
  };

  const handleMarkReady = () => {
    Alert.alert(
      'Ready for Handoff?',
      'The customer will be notified to come take over.',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Mark Ready',
          onPress: async () => {
            await markHandoffReady(id);
          },
        },
      ]
    );
  };

  const handleCancel = () => {
    Alert.alert('Cancel Job', 'Are you sure you want to cancel?', [
      { text: 'No', style: 'cancel' },
      {
        text: 'Yes, Cancel',
        style: 'destructive',
        onPress: async () => {
          await cancelJob(id);
          router.back();
        },
      },
    ]);
  };

  if (!activeJob && isLoadingJob) {
    return <LoadingOverlay visible message="Loading..." />;
  }

  if (!activeJob) {
    return (
      <SafeAreaView style={styles.container}>
        <Text style={styles.notFound}>Job not found</Text>
      </SafeAreaView>
    );
  }

  const canCheckin = activeJob.status === 'accepted' || activeJob.status === 'en_route';
  const isActive = !['completed', 'cancelled', 'disputed'].includes(activeJob.status);
  const canMarkReady = ['checked_in', 'in_line'].includes(activeJob.status);

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView
        contentContainerStyle={styles.scroll}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        {/* Map */}
        <MapPreview
          lat={activeJob.lat}
          lng={activeJob.lng}
          height={180}
          title={activeJob.place_name}
        />

        <View style={styles.content}>
          {/* Header */}
          <View style={styles.headerRow}>
            <View style={{ flex: 1 }}>
              <StatusBadge status={activeJob.status} />
              <Text style={styles.placeName}>{activeJob.place_name}</Text>
              <Text style={styles.address}>{activeJob.address}</Text>
            </View>
            <View style={styles.payoutBox}>
              <Text style={styles.payoutAmount}>
                {formatCentsShort(activeJob.worker_payout_cents)}
              </Text>
            </View>
          </View>

          {/* Check-in Button */}
          {canCheckin && (
            <Button
              title="Check In — I've Arrived"
              onPress={() => router.push(`/worker/checkin/${id}`)}
              size="lg"
              style={{ marginBottom: 16 }}
            />
          )}

          {/* Quick Updates */}
          {isActive && !canCheckin && (
            <>
              <Text style={styles.sectionTitle}>Send Update</Text>
              <View style={styles.quickUpdates}>
                {QUICK_UPDATES.map((item) => (
                  <TouchableOpacity
                    key={item.label}
                    style={styles.quickButton}
                    onPress={() => handleQuickUpdate(item.note)}
                    disabled={sendingUpdate}
                  >
                    <Text style={styles.quickText}>{item.label}</Text>
                  </TouchableOpacity>
                ))}
              </View>

              {/* Photo Upload */}
              <PhotoUploader
                photoUri={photo}
                onPhotoSelected={setPhoto}
                label="Upload Photo Update"
              />
              {photo && (
                <Button
                  title="Send Photo"
                  onPress={handlePhotoUpdate}
                  loading={sendingUpdate}
                  variant="outline"
                  size="md"
                  style={{ marginBottom: 16 }}
                />
              )}
            </>
          )}

          {/* Handoff Ready */}
          {canMarkReady && (
            <Button
              title="Mark Handoff Ready"
              onPress={handleMarkReady}
              variant="primary"
              size="lg"
              style={{ marginBottom: 16 }}
            />
          )}

          {/* Waiting for customer to confirm */}
          {activeJob.status === 'handoff_ready' && (
            <View style={styles.waitingBox}>
              <Ionicons name="hourglass" size={24} color={Colors.accent} />
              <Text style={styles.waitingText}>
                Waiting for customer to confirm handoff...
              </Text>
            </View>
          )}

          {/* Updates Timeline */}
          {jobUpdates.length > 0 && (
            <>
              <Text style={styles.sectionTitle}>Activity</Text>
              {jobUpdates.map((update) => (
                <View key={update.id} style={styles.updateItem}>
                  <View style={styles.updateDot} />
                  <View style={styles.updateContent}>
                    <Text style={styles.updateNote}>
                      {update.note || update.update_type}
                    </Text>
                    <Text style={styles.updateTime}>
                      {formatTimeAgo(update.created_at)}
                    </Text>
                  </View>
                </View>
              ))}
            </>
          )}

          {/* Cancel */}
          {isActive && (
            <Button
              title="Cancel Job"
              onPress={handleCancel}
              variant="ghost"
              size="sm"
              textStyle={{ color: Colors.error }}
              style={{ marginTop: 16 }}
            />
          )}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.white,
  },
  scroll: {
    paddingBottom: 40,
  },
  notFound: {
    textAlign: 'center',
    marginTop: 40,
    fontSize: 16,
    color: Colors.textMuted,
  },
  content: {
    paddingHorizontal: 20,
    paddingTop: 16,
  },
  headerRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  placeName: {
    fontSize: 20,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginTop: 8,
  },
  address: {
    fontSize: 14,
    color: Colors.textSecondary,
    marginTop: 2,
  },
  payoutBox: {
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: Colors.success + '12',
    borderRadius: 14,
    paddingHorizontal: 16,
    paddingVertical: 12,
  },
  payoutAmount: {
    fontSize: 24,
    fontWeight: '800',
    color: Colors.success,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginBottom: 10,
  },
  quickUpdates: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginBottom: 20,
  },
  quickButton: {
    backgroundColor: Colors.primary + '10',
    borderRadius: 20,
    paddingVertical: 8,
    paddingHorizontal: 14,
  },
  quickText: {
    fontSize: 13,
    fontWeight: '600',
    color: Colors.primary,
  },
  waitingBox: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    backgroundColor: Colors.accent + '10',
    borderRadius: 14,
    padding: 16,
    marginBottom: 20,
  },
  waitingText: {
    flex: 1,
    fontSize: 14,
    color: Colors.accent,
    fontWeight: '500',
  },
  updateItem: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 10,
    marginBottom: 12,
  },
  updateDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: Colors.primary,
    marginTop: 6,
  },
  updateContent: {
    flex: 1,
  },
  updateNote: {
    fontSize: 14,
    color: Colors.textPrimary,
  },
  updateTime: {
    fontSize: 12,
    color: Colors.textMuted,
    marginTop: 2,
  },
});
