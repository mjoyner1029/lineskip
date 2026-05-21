import React, { useEffect, useCallback, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Alert,
  Image,
  RefreshControl,
} from 'react-native';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { Colors } from '../../../src/constants/colors';
import { Button } from '../../../src/components/Button';
import { StatusBadge } from '../../../src/components/StatusBadge';
import { MapPreview } from '../../../src/components/MapPreview';
import { LoadingOverlay } from '../../../src/components/LoadingOverlay';
import { useJobsStore } from '../../../src/features/jobs/store';
import { formatCentsShort } from '../../../src/utils/currency';
import { formatTimeAgo, formatWaitTime } from '../../../src/utils/time';
import { getLineTypeLabel } from '../../../src/utils/status';
import { connectSocket, joinJobRoom, leaveJobRoom, getSocket } from '../../../src/services/socket';

export default function TrackingScreen() {
  const { jobId } = useLocalSearchParams<{ jobId: string }>();
  const router = useRouter();
  const {
    activeJob,
    jobUpdates,
    isLoadingJob,
    fetchJob,
    fetchUpdates,
    cancelJob,
    confirmComplete,
  } = useJobsStore();

  const [refreshing, setRefreshing] = useState(false);
  const [workerLat, setWorkerLat] = useState<number | undefined>();
  const [workerLng, setWorkerLng] = useState<number | undefined>();

  const id = parseInt(jobId!);

  const loadData = useCallback(async () => {
    await Promise.all([fetchJob(id), fetchUpdates(id)]);
  }, [id]);

  useEffect(() => {
    loadData();

    // Setup socket
    (async () => {
      try {
        await connectSocket();
        joinJobRoom(id);

        const socket = getSocket();
        if (socket) {
          socket.on('worker_location_updated', (data: any) => {
            if (data.job_id === id) {
              setWorkerLat(data.lat);
              setWorkerLng(data.lng);
            }
          });

          socket.on('job_status_changed', (data: any) => {
            if (data.job_id === id) {
              fetchJob(id);
            }
          });

          socket.on('job_update_created', () => {
            fetchUpdates(id);
          });
        }
      } catch {}
    })();

    return () => {
      leaveJobRoom(id);
    };
  }, [id]);

  const onRefresh = async () => {
    setRefreshing(true);
    await loadData();
    setRefreshing(false);
  };

  const handleCancel = () => {
    Alert.alert(
      'Cancel Request',
      'Are you sure? Payment hold will be released.',
      [
        { text: 'No', style: 'cancel' },
        {
          text: 'Yes, Cancel',
          style: 'destructive',
          onPress: async () => {
            await cancelJob(id);
            router.back();
          },
        },
      ]
    );
  };

  const handleConfirmHandoff = () => {
    Alert.alert(
      'Confirm Handoff',
      'Have you taken over the line spot?',
      [
        { text: 'Not yet', style: 'cancel' },
        {
          text: 'Yes, complete job',
          onPress: async () => {
            await confirmComplete(id);
            router.replace(`/customer/rate/${id}`);
          },
        },
      ]
    );
  };

  if (!activeJob && isLoadingJob) {
    return <LoadingOverlay visible message="Loading job..." />;
  }

  if (!activeJob) {
    return (
      <SafeAreaView style={styles.container}>
        <Text style={styles.errorText}>Job not found</Text>
      </SafeAreaView>
    );
  }

  const latestPhoto = jobUpdates.find((u) => u.photo_url)?.photo_url;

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
          height={220}
          workerLat={workerLat}
          workerLng={workerLng}
          title={activeJob.place_name}
        />

        {/* Status */}
        <View style={styles.statusSection}>
          <StatusBadge status={activeJob.status} />
          <Text style={styles.placeName}>{activeJob.place_name}</Text>
          <Text style={styles.address}>{activeJob.address}</Text>
        </View>

        {/* Worker Info */}
        {activeJob.worker && (
          <View style={styles.workerCard}>
            <View style={styles.workerAvatar}>
              <Text style={styles.workerInitial}>
                {activeJob.worker.full_name.charAt(0)}
              </Text>
            </View>
            <View style={styles.workerInfo}>
              <Text style={styles.workerName}>{activeJob.worker.full_name}</Text>
              {activeJob.worker.rating_avg > 0 && (
                <View style={styles.ratingRow}>
                  <Ionicons name="star" size={14} color={Colors.warning} />
                  <Text style={styles.ratingText}>
                    {activeJob.worker.rating_avg.toFixed(1)}
                  </Text>
                </View>
              )}
            </View>
          </View>
        )}

        {/* Latest Photo Proof */}
        {latestPhoto && (
          <View style={styles.proofSection}>
            <Text style={styles.sectionTitle}>Latest Photo Proof</Text>
            <Image source={{ uri: latestPhoto }} style={styles.proofImage} />
          </View>
        )}

        {/* Updates */}
        {jobUpdates.length > 0 && (
          <View style={styles.updatesSection}>
            <Text style={styles.sectionTitle}>Updates</Text>
            {jobUpdates.slice(0, 10).map((update) => (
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
          </View>
        )}

        {/* Actions */}
        <View style={styles.actions}>
          {activeJob.status === 'handoff_ready' && (
            <Button
              title="Confirm Handoff"
              onPress={handleConfirmHandoff}
              variant="primary"
              size="lg"
            />
          )}

          {activeJob.status !== 'completed' &&
            activeJob.status !== 'cancelled' && (
              <Button
                title="Cancel Request"
                onPress={handleCancel}
                variant="danger"
                size="md"
                style={{ marginTop: 8 }}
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
  errorText: {
    textAlign: 'center',
    marginTop: 40,
    fontSize: 16,
    color: Colors.textMuted,
  },
  statusSection: {
    paddingHorizontal: 20,
    paddingTop: 16,
    gap: 6,
  },
  placeName: {
    fontSize: 20,
    fontWeight: '700',
    color: Colors.textPrimary,
  },
  address: {
    fontSize: 14,
    color: Colors.textSecondary,
  },
  workerCard: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    marginHorizontal: 20,
    marginTop: 16,
    backgroundColor: Colors.background,
    borderRadius: 14,
    padding: 14,
  },
  workerAvatar: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: Colors.primary,
    alignItems: 'center',
    justifyContent: 'center',
  },
  workerInitial: {
    fontSize: 18,
    fontWeight: '700',
    color: Colors.white,
  },
  workerInfo: {
    gap: 2,
  },
  workerName: {
    fontSize: 16,
    fontWeight: '600',
    color: Colors.textPrimary,
  },
  ratingRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  ratingText: {
    fontSize: 13,
    color: Colors.textSecondary,
    fontWeight: '500',
  },
  proofSection: {
    paddingHorizontal: 20,
    marginTop: 20,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginBottom: 10,
  },
  proofImage: {
    height: 200,
    borderRadius: 12,
    width: '100%',
    backgroundColor: Colors.borderLight,
  },
  updatesSection: {
    paddingHorizontal: 20,
    marginTop: 20,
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
  actions: {
    paddingHorizontal: 20,
    marginTop: 24,
  },
});
