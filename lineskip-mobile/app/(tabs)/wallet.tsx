import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  RefreshControl,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { Colors } from '../../src/constants/colors';
import { useAuthStore } from '../../src/features/auth/store';
import { workerApi, paymentsApi } from '../../src/features/payments/api';
import { formatCents } from '../../src/utils/currency';
import { Earnings, Payment } from '../../src/types';

export default function WalletScreen() {
  const { user } = useAuthStore();
  const isWorker = user?.role === 'worker' || user?.role === 'both';

  const [earnings, setEarnings] = useState<Earnings | null>(null);
  const [payments, setPayments] = useState<Payment[]>([]);
  const [refreshing, setRefreshing] = useState(false);

  const loadData = async () => {
    try {
      if (isWorker) {
        const res = await workerApi.getEarnings();
        setEarnings(res.data.data || null);
      }
      const pRes = await paymentsApi.getHistory(
        isWorker ? 'worker' : 'customer'
      );
      setPayments(pRes.data.data || []);
    } catch {}
  };

  useEffect(() => {
    loadData();
  }, []);

  const onRefresh = async () => {
    setRefreshing(true);
    await loadData();
    setRefreshing(false);
  };

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView
        contentContainerStyle={styles.scroll}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        <Text style={styles.title}>Wallet</Text>

        {/* Earnings Summary (Worker) */}
        {isWorker && earnings && (
          <View style={styles.earningsCard}>
            <Text style={styles.earningsLabel}>Total Earned</Text>
            <Text style={styles.earningsAmount}>
              {formatCents(earnings.total_earned_cents)}
            </Text>
            <View style={styles.earningsRow}>
              <StatItem
                icon="hourglass-outline"
                label="Pending"
                value={formatCents(earnings.pending_payout_cents)}
              />
              <StatItem
                icon="heart-outline"
                label="Tips"
                value={formatCents(earnings.tips_earned_cents)}
              />
              <StatItem
                icon="checkmark-circle-outline"
                label="Jobs"
                value={earnings.completed_jobs_count.toString()}
              />
            </View>
          </View>
        )}

        {/* Customer spend summary */}
        {!isWorker && (
          <View style={styles.earningsCard}>
            <Text style={styles.earningsLabel}>Total Spent</Text>
            <Text style={styles.earningsAmount}>
              {formatCents(
                payments.reduce((sum, p) => sum + p.total_cents, 0)
              )}
            </Text>
            <Text style={styles.earningsSub}>
              {payments.length} payment{payments.length !== 1 ? 's' : ''}
            </Text>
          </View>
        )}

        {/* Payment History */}
        <Text style={styles.sectionTitle}>Payment History</Text>
        {payments.length === 0 ? (
          <View style={styles.emptyBox}>
            <Ionicons
              name="receipt-outline"
              size={32}
              color={Colors.textMuted}
            />
            <Text style={styles.emptyText}>No payments yet</Text>
          </View>
        ) : (
          payments.map((payment) => (
            <View key={payment.id} style={styles.paymentRow}>
              <View style={styles.paymentInfo}>
                <Text style={styles.paymentId}>Job #{payment.job_id}</Text>
                <Text style={styles.paymentStatus}>{payment.status}</Text>
              </View>
              <Text style={styles.paymentAmount}>
                {formatCents(payment.total_cents)}
              </Text>
            </View>
          ))
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

function StatItem({
  icon,
  label,
  value,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  label: string;
  value: string;
}) {
  return (
    <View style={styles.statItem}>
      <Ionicons name={icon} size={18} color={Colors.white + 'BB'} />
      <Text style={styles.statValue}>{value}</Text>
      <Text style={styles.statLabel}>{label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  scroll: {
    paddingHorizontal: 20,
    paddingBottom: 24,
  },
  title: {
    fontSize: 28,
    fontWeight: '800',
    color: Colors.textPrimary,
    marginTop: 8,
    marginBottom: 20,
  },
  earningsCard: {
    backgroundColor: Colors.primary,
    borderRadius: 20,
    padding: 24,
    marginBottom: 24,
  },
  earningsLabel: {
    fontSize: 14,
    color: Colors.white + 'AA',
    fontWeight: '500',
  },
  earningsAmount: {
    fontSize: 36,
    fontWeight: '800',
    color: Colors.white,
    marginTop: 4,
  },
  earningsSub: {
    fontSize: 14,
    color: Colors.white + 'BB',
    marginTop: 4,
  },
  earningsRow: {
    flexDirection: 'row',
    marginTop: 20,
    gap: 12,
  },
  statItem: {
    flex: 1,
    alignItems: 'center',
    gap: 4,
    backgroundColor: Colors.white + '15',
    borderRadius: 12,
    paddingVertical: 12,
  },
  statValue: {
    fontSize: 16,
    fontWeight: '700',
    color: Colors.white,
  },
  statLabel: {
    fontSize: 11,
    color: Colors.white + 'BB',
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginBottom: 12,
  },
  emptyBox: {
    alignItems: 'center',
    paddingVertical: 32,
    gap: 8,
  },
  emptyText: {
    fontSize: 14,
    color: Colors.textMuted,
  },
  paymentRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: Colors.white,
    borderRadius: 12,
    padding: 14,
    marginBottom: 8,
    borderWidth: 1,
    borderColor: Colors.border,
  },
  paymentInfo: {
    gap: 2,
  },
  paymentId: {
    fontSize: 14,
    fontWeight: '600',
    color: Colors.textPrimary,
  },
  paymentStatus: {
    fontSize: 12,
    color: Colors.textSecondary,
    textTransform: 'capitalize',
  },
  paymentAmount: {
    fontSize: 16,
    fontWeight: '700',
    color: Colors.textPrimary,
  },
});
