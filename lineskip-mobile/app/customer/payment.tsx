import React, { useState } from 'react';
import { View, Text, StyleSheet, Alert } from 'react-native';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { Colors } from '../../src/constants/colors';
import { Button } from '../../src/components/Button';
import { useJobsStore } from '../../src/features/jobs/store';
import { formatCents } from '../../src/utils/currency';
import { LineType } from '../../src/types';

export default function PaymentScreen() {
  const router = useRouter();
  const params = useLocalSearchParams<{
    placeName: string;
    address: string;
    lat: string;
    lng: string;
    lineType: string;
    notes: string;
    waitMinutes: string;
    workerPayoutCents: string;
    platformFeeCents: string;
    totalCents: string;
    timeOfDayLabel: string;
    isPriority: string;
    arrivalEta: string;
  }>();

  const { createJob } = useJobsStore();
  const [loading, setLoading] = useState(false);

  const workerPayoutCents = parseInt(params.workerPayoutCents || '0');
  const platformFeeCents = parseInt(params.platformFeeCents || '0');
  const totalCents = parseInt(params.totalCents || '0');
  const timeOfDayLabel = params.timeOfDayLabel || 'Standard';
  const isPriority = params.isPriority === '1';

  const handlePost = async () => {
    setLoading(true);
    try {
      const job = await createJob({
        place_name: params.placeName!,
        address: params.address!,
        lat: parseFloat(params.lat!),
        lng: parseFloat(params.lng!),
        line_type: params.lineType as LineType,
        notes: params.notes || undefined,
        estimated_wait_minutes: parseInt(params.waitMinutes || '30'),
        customer_arrival_eta_minutes: params.arrivalEta
          ? parseInt(params.arrivalEta)
          : undefined,
        is_priority: isPriority,
      });

      router.replace(`/customer/tracking/${job.id}`);
    } catch (error: any) {
      const msg = error.response?.data?.message || 'Failed to create request';
      Alert.alert('Error', msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <View style={styles.content}>
        <Text style={styles.title}>Confirm & Pay</Text>

        {/* Summary Card */}
        <View style={styles.summaryCard}>
          <Text style={styles.placeName}>{params.placeName}</Text>
          <Text style={styles.address}>{params.address}</Text>

          {isPriority && (
            <View style={styles.priorityBadge}>
              <Ionicons name="flash" size={14} color={Colors.primary} />
              <Text style={styles.priorityBadgeText}>Speed Priority</Text>
            </View>
          )}

          <View style={styles.divider} />

          <View style={styles.lineItem}>
            <Text style={styles.lineLabel}>Worker payout</Text>
            <Text style={styles.lineValue}>{formatCents(workerPayoutCents)}</Text>
          </View>
          <View style={styles.lineItem}>
            <Text style={styles.lineLabel}>Service fee</Text>
            <Text style={styles.lineValue}>{formatCents(platformFeeCents)}</Text>
          </View>

          <View style={styles.divider} />

          <View style={styles.lineItem}>
            <Text style={styles.totalLabel}>Total</Text>
            <Text style={styles.totalValue}>{formatCents(totalCents)}</Text>
          </View>
        </View>

        {/* Payment Notice */}
        <View style={styles.notice}>
          <Ionicons name="information-circle" size={20} color={Colors.primary} />
          <Text style={styles.noticeText}>
            Your card will be authorized now and charged only when the job is completed.
          </Text>
        </View>

        {/* Mock Card Input */}
        <View style={styles.cardBox}>
          <Ionicons name="card" size={22} color={Colors.textSecondary} />
          <Text style={styles.cardText}>•••• •••• •••• 4242</Text>
          <Text style={styles.cardBrand}>Visa</Text>
        </View>

        <View style={styles.spacer} />

        <Button
          title={`Post Request — ${formatCents(totalCents)}`}
          onPress={handlePost}
          loading={loading}
          size="lg"
        />

        <Text style={styles.disclaimer}>
          By posting, you agree to our Terms of Service.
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
    paddingHorizontal: 20,
    paddingTop: 16,
  },
  title: {
    fontSize: 24,
    fontWeight: '800',
    color: Colors.textPrimary,
    marginBottom: 20,
  },
  summaryCard: {
    backgroundColor: Colors.background,
    borderRadius: 16,
    padding: 20,
    marginBottom: 20,
  },
  placeName: {
    fontSize: 17,
    fontWeight: '600',
    color: Colors.textPrimary,
  },
  address: {
    fontSize: 14,
    color: Colors.textSecondary,
    marginTop: 4,
  },
  priorityBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: Colors.primary + '12',
    borderRadius: 8,
    paddingHorizontal: 10,
    paddingVertical: 6,
    alignSelf: 'flex-start',
    marginTop: 10,
  },
  priorityBadgeText: {
    fontSize: 13,
    fontWeight: '600',
    color: Colors.primary,
  },
  divider: {
    height: 1,
    backgroundColor: Colors.border,
    marginVertical: 14,
  },
  lineItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  lineLabel: {
    fontSize: 15,
    color: Colors.textSecondary,
  },
  lineValue: {
    fontSize: 15,
    fontWeight: '500',
    color: Colors.textPrimary,
  },
  totalLabel: {
    fontSize: 17,
    fontWeight: '700',
    color: Colors.textPrimary,
  },
  totalValue: {
    fontSize: 17,
    fontWeight: '700',
    color: Colors.textPrimary,
  },
  notice: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 10,
    backgroundColor: Colors.primary + '08',
    borderRadius: 12,
    padding: 14,
    marginBottom: 20,
  },
  noticeText: {
    flex: 1,
    fontSize: 13,
    color: Colors.textSecondary,
    lineHeight: 18,
  },
  cardBox: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    backgroundColor: Colors.background,
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: Colors.border,
  },
  cardText: {
    flex: 1,
    fontSize: 15,
    color: Colors.textPrimary,
    fontWeight: '500',
  },
  cardBrand: {
    fontSize: 13,
    color: Colors.textMuted,
    fontWeight: '600',
  },
  spacer: {
    flex: 1,
  },
  disclaimer: {
    textAlign: 'center',
    fontSize: 12,
    color: Colors.textMuted,
    marginTop: 12,
    marginBottom: 24,
  },
});
