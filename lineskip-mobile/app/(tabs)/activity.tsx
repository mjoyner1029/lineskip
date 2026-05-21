import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
} from 'react-native';
import { useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Colors } from '../../src/constants/colors';
import { StatusBadge } from '../../src/components/StatusBadge';
import { EmptyState } from '../../src/components/EmptyState';
import { useAuthStore } from '../../src/features/auth/store';
import { useJobsStore } from '../../src/features/jobs/store';
import { formatCentsShort } from '../../src/utils/currency';
import { formatDateTime } from '../../src/utils/time';
import { getLineTypeLabel } from '../../src/utils/status';
import { Job } from '../../src/types';

export default function ActivityScreen() {
  const router = useRouter();
  const { user } = useAuthStore();
  const { customerHistory, workerHistory, fetchHistory } = useJobsStore();

  const [activeTab, setActiveTab] = useState<'customer' | 'worker'>('customer');
  const [refreshing, setRefreshing] = useState(false);

  const isWorker = user?.role === 'worker' || user?.role === 'both';
  const isCustomer = user?.role === 'customer' || user?.role === 'both';

  useEffect(() => {
    if (isCustomer) fetchHistory('customer');
    if (isWorker) fetchHistory('worker');
  }, []);

  const onRefresh = async () => {
    setRefreshing(true);
    await fetchHistory(activeTab);
    setRefreshing(false);
  };

  const data = activeTab === 'customer' ? customerHistory : workerHistory;

  const handleJobPress = (job: Job) => {
    if (job.status === 'completed' || job.status === 'cancelled') {
      // View details only
      return;
    }
    if (activeTab === 'customer') {
      router.push(`/customer/tracking/${job.id}`);
    } else {
      router.push(`/worker/active-job/${job.id}`);
    }
  };

  const renderJob = ({ item }: { item: Job }) => (
    <TouchableOpacity
      style={styles.jobCard}
      onPress={() => handleJobPress(item)}
      activeOpacity={0.7}
    >
      <View style={styles.jobHeader}>
        <Text style={styles.placeName} numberOfLines={1}>
          {item.place_name}
        </Text>
        <StatusBadge status={item.status} size="sm" />
      </View>
      <Text style={styles.address} numberOfLines={1}>{item.address}</Text>
      <View style={styles.jobFooter}>
        <Text style={styles.lineType}>{getLineTypeLabel(item.line_type)}</Text>
        <Text style={styles.amount}>
          {formatCentsShort(item.worker_payout_cents)}
        </Text>
        <Text style={styles.date}>{formatDateTime(item.created_at)}</Text>
      </View>
    </TouchableOpacity>
  );

  return (
    <SafeAreaView style={styles.container}>
      <Text style={styles.title}>Activity</Text>

      {/* Tab Switcher (for "both" role users) */}
      {isCustomer && isWorker && (
        <View style={styles.tabs}>
          <TouchableOpacity
            style={[styles.tab, activeTab === 'customer' && styles.activeTab]}
            onPress={() => setActiveTab('customer')}
          >
            <Text
              style={[
                styles.tabText,
                activeTab === 'customer' && styles.activeTabText,
              ]}
            >
              My Requests
            </Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[styles.tab, activeTab === 'worker' && styles.activeTab]}
            onPress={() => setActiveTab('worker')}
          >
            <Text
              style={[
                styles.tabText,
                activeTab === 'worker' && styles.activeTabText,
              ]}
            >
              My Jobs
            </Text>
          </TouchableOpacity>
        </View>
      )}

      <FlatList
        data={data}
        keyExtractor={(item) => item.id.toString()}
        renderItem={renderJob}
        contentContainerStyle={styles.list}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
        ListEmptyComponent={
          <EmptyState
            icon="receipt-outline"
            title="No activity yet"
            message={
              activeTab === 'customer'
                ? 'Your requests will appear here'
                : 'Your completed jobs will appear here'
            }
          />
        }
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  title: {
    fontSize: 28,
    fontWeight: '800',
    color: Colors.textPrimary,
    paddingHorizontal: 20,
    marginTop: 8,
    marginBottom: 16,
  },
  tabs: {
    flexDirection: 'row',
    paddingHorizontal: 20,
    marginBottom: 16,
    gap: 8,
  },
  tab: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 10,
    backgroundColor: Colors.white,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: Colors.border,
  },
  activeTab: {
    backgroundColor: Colors.primary,
    borderColor: Colors.primary,
  },
  tabText: {
    fontSize: 14,
    fontWeight: '600',
    color: Colors.textSecondary,
  },
  activeTabText: {
    color: Colors.white,
  },
  list: {
    paddingHorizontal: 20,
    paddingBottom: 24,
  },
  jobCard: {
    backgroundColor: Colors.white,
    borderRadius: 14,
    padding: 16,
    marginBottom: 10,
    borderWidth: 1,
    borderColor: Colors.border,
  },
  jobHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 4,
  },
  placeName: {
    fontSize: 16,
    fontWeight: '600',
    color: Colors.textPrimary,
    flex: 1,
    marginRight: 8,
  },
  address: {
    fontSize: 13,
    color: Colors.textSecondary,
    marginBottom: 10,
  },
  jobFooter: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  lineType: {
    fontSize: 12,
    color: Colors.textMuted,
    fontWeight: '500',
  },
  amount: {
    fontSize: 15,
    fontWeight: '700',
    color: Colors.success,
  },
  date: {
    fontSize: 12,
    color: Colors.textMuted,
    marginLeft: 'auto',
  },
});
