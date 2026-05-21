import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, Alert } from 'react-native';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { Colors } from '../../../src/constants/colors';
import { Button } from '../../../src/components/Button';
import { MapPreview } from '../../../src/components/MapPreview';
import { LoadingOverlay } from '../../../src/components/LoadingOverlay';
import { useJobsStore } from '../../../src/features/jobs/store';
import { formatCentsShort, formatCents } from '../../../src/utils/currency';
import { formatWaitTime, formatTimeAgo } from '../../../src/utils/time';
import { getLineTypeLabel } from '../../../src/utils/status';

export default function JobDetailScreen() {
  const { jobId } = useLocalSearchParams<{ jobId: string }>();
  const router = useRouter();
  const { activeJob, isLoadingJob, fetchJob, acceptJob } = useJobsStore();
  const [accepting, setAccepting] = useState(false);

  const id = parseInt(jobId!);

  useEffect(() => {
    fetchJob(id);
  }, [id]);

  const handleAccept = async () => {
    Alert.alert(
      'Accept Job',
      `You'll earn ${formatCentsShort(activeJob?.worker_payout_cents || 0)}. Accept this job?`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Accept',
          onPress: async () => {
            setAccepting(true);
            try {
              await acceptJob(id);
              router.replace(`/worker/active-job/${id}`);
            } catch (error: any) {
              Alert.alert(
                'Error',
                error.response?.data?.message || 'Failed to accept job'
              );
            } finally {
              setAccepting(false);
            }
          },
        },
      ]
    );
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

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView contentContainerStyle={styles.scroll}>
        <MapPreview
          lat={activeJob.lat}
          lng={activeJob.lng}
          height={200}
          title={activeJob.place_name}
        />

        <View style={styles.content}>
          {/* Payout */}
          <View style={styles.payoutBanner}>
            <Text style={styles.payoutLabel}>You'll earn</Text>
            <Text style={styles.payoutAmount}>
              {formatCentsShort(activeJob.worker_payout_cents)}
            </Text>
          </View>

          {/* Details */}
          <Text style={styles.placeName}>{activeJob.place_name}</Text>
          <Text style={styles.address}>{activeJob.address}</Text>

          <View style={styles.detailsGrid}>
            <DetailItem
              icon="pricetag-outline"
              label="Type"
              value={getLineTypeLabel(activeJob.line_type)}
            />
            <DetailItem
              icon="time-outline"
              label="Est. Wait"
              value={formatWaitTime(activeJob.estimated_wait_minutes)}
            />
            <DetailItem
              icon="calendar-outline"
              label="Posted"
              value={formatTimeAgo(activeJob.created_at)}
            />
            {activeJob.customer_arrival_eta_minutes && (
              <DetailItem
                icon="walk-outline"
                label="Customer ETA"
                value={`~${activeJob.customer_arrival_eta_minutes} min`}
              />
            )}
          </View>

          {activeJob.notes && (
            <View style={styles.notesBox}>
              <Ionicons name="chatbubble-outline" size={16} color={Colors.textSecondary} />
              <Text style={styles.notesText}>{activeJob.notes}</Text>
            </View>
          )}

          {/* Customer info */}
          {activeJob.customer && (
            <View style={styles.customerCard}>
              <Text style={styles.customerLabel}>Customer</Text>
              <Text style={styles.customerName}>
                {activeJob.customer.full_name}
              </Text>
              {activeJob.customer.rating_avg > 0 && (
                <View style={styles.ratingRow}>
                  <Ionicons name="star" size={14} color={Colors.warning} />
                  <Text style={styles.ratingText}>
                    {activeJob.customer.rating_avg.toFixed(1)}
                  </Text>
                </View>
              )}
            </View>
          )}
        </View>
      </ScrollView>

      {activeJob.status === 'open' && (
        <View style={styles.footer}>
          <Button
            title={`Accept — ${formatCentsShort(activeJob.worker_payout_cents)}`}
            onPress={handleAccept}
            loading={accepting}
            size="lg"
          />
        </View>
      )}
    </SafeAreaView>
  );
}

function DetailItem({
  icon,
  label,
  value,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  label: string;
  value: string;
}) {
  return (
    <View style={styles.detailItem}>
      <Ionicons name={icon} size={18} color={Colors.primary} />
      <View>
        <Text style={styles.detailLabel}>{label}</Text>
        <Text style={styles.detailValue}>{value}</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.white,
  },
  scroll: {
    paddingBottom: 100,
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
  payoutBanner: {
    backgroundColor: Colors.success + '12',
    borderRadius: 14,
    padding: 16,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  payoutLabel: {
    fontSize: 15,
    color: Colors.success,
    fontWeight: '500',
  },
  payoutAmount: {
    fontSize: 28,
    fontWeight: '800',
    color: Colors.success,
  },
  placeName: {
    fontSize: 22,
    fontWeight: '700',
    color: Colors.textPrimary,
  },
  address: {
    fontSize: 14,
    color: Colors.textSecondary,
    marginTop: 4,
    marginBottom: 16,
  },
  detailsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
    marginBottom: 16,
  },
  detailItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: Colors.background,
    borderRadius: 10,
    paddingVertical: 10,
    paddingHorizontal: 12,
    minWidth: '45%',
  },
  detailLabel: {
    fontSize: 11,
    color: Colors.textMuted,
    fontWeight: '500',
  },
  detailValue: {
    fontSize: 14,
    fontWeight: '600',
    color: Colors.textPrimary,
  },
  notesBox: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 8,
    backgroundColor: Colors.background,
    borderRadius: 12,
    padding: 14,
    marginBottom: 16,
  },
  notesText: {
    flex: 1,
    fontSize: 14,
    color: Colors.textSecondary,
    lineHeight: 20,
  },
  customerCard: {
    backgroundColor: Colors.background,
    borderRadius: 12,
    padding: 14,
    gap: 4,
  },
  customerLabel: {
    fontSize: 12,
    color: Colors.textMuted,
    fontWeight: '500',
  },
  customerName: {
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
  },
  footer: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    backgroundColor: Colors.white,
    paddingHorizontal: 20,
    paddingVertical: 16,
    paddingBottom: 36,
    borderTopWidth: 1,
    borderTopColor: Colors.border,
  },
});
