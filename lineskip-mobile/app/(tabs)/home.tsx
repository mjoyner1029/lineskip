import React, { useEffect, useState, useCallback } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  RefreshControl,
  TouchableOpacity,
  Switch,
} from 'react-native';
import { useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { Colors } from '../../src/constants/colors';
import { Button } from '../../src/components/Button';
import { JobCard } from '../../src/components/JobCard';
import { StatusBadge } from '../../src/components/StatusBadge';
import { EmptyState } from '../../src/components/EmptyState';
import { useAuthStore } from '../../src/features/auth/store';
import { useJobsStore } from '../../src/features/jobs/store';
import { workerApi } from '../../src/features/payments/api';
import { getCurrentLocation } from '../../src/services/location';
import { formatCentsShort } from '../../src/utils/currency';

export default function HomeScreen() {
  const router = useRouter();
  const { user } = useAuthStore();
  const {
    nearbyJobs,
    isLoadingNearby,
    activeJob,
    fetchNearbyJobs,
    fetchJob,
  } = useJobsStore();

  const [isOnline, setIsOnline] = useState(false);
  const [refreshing, setRefreshing] = useState(false);

  const isWorker = user?.role === 'worker' || user?.role === 'both';
  const isCustomer = user?.role === 'customer' || user?.role === 'both';

  const loadData = useCallback(async () => {
    const loc = await getCurrentLocation();
    if (loc && isWorker) {
      await fetchNearbyJobs(loc.lat, loc.lng);
    }
  }, [isWorker]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const onRefresh = async () => {
    setRefreshing(true);
    await loadData();
    setRefreshing(false);
  };

  const toggleOnline = async (value: boolean) => {
    setIsOnline(value);
    try {
      await workerApi.toggleAvailability(value);
      if (value) {
        const loc = await getCurrentLocation();
        if (loc) {
          await workerApi.updateLocation(loc.lat, loc.lng);
          await fetchNearbyJobs(loc.lat, loc.lng);
        }
      }
    } catch (err) {
      setIsOnline(!value);
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView
        contentContainerStyle={styles.scroll}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        {/* Header */}
        <View style={styles.header}>
          <View>
            <Text style={styles.greeting}>
              Hi, {user?.full_name?.split(' ')[0]} 👋
            </Text>
            <Text style={styles.tagline}>Buy your time back.</Text>
          </View>
          <View style={styles.logoBox}>
            <Text style={styles.logo}>⏳</Text>
          </View>
        </View>

        {/* Customer CTA */}
        {isCustomer && (
          <TouchableOpacity
            style={styles.ctaCard}
            onPress={() => router.push('/customer/create-request')}
            activeOpacity={0.8}
          >
            <View style={styles.ctaContent}>
              <Ionicons name="add-circle" size={28} color={Colors.white} />
              <View style={styles.ctaText}>
                <Text style={styles.ctaTitle}>Request a Line Holder</Text>
                <Text style={styles.ctaSubtitle}>
                  Someone nearby will wait for you
                </Text>
              </View>
            </View>
            <Ionicons name="chevron-forward" size={24} color={Colors.white} />
          </TouchableOpacity>
        )}

        {/* Active Job Card */}
        {activeJob && activeJob.status !== 'completed' && activeJob.status !== 'cancelled' && (
          <TouchableOpacity
            style={styles.activeCard}
            onPress={() => {
              if (activeJob.worker_id === user?.id) {
                router.push(`/worker/active-job/${activeJob.id}`);
              } else {
                router.push(`/customer/tracking/${activeJob.id}`);
              }
            }}
          >
            <View style={styles.activeHeader}>
              <Text style={styles.activeLabel}>Active Job</Text>
              <StatusBadge status={activeJob.status} size="sm" />
            </View>
            <Text style={styles.activePlaceName}>{activeJob.place_name}</Text>
            <Text style={styles.activeAddress}>{activeJob.address}</Text>
            <Text style={styles.activePayout}>
              {formatCentsShort(activeJob.worker_payout_cents)}
            </Text>
          </TouchableOpacity>
        )}

        {/* Worker Section */}
        {isWorker && (
          <>
            <View style={styles.workerToggle}>
              <View>
                <Text style={styles.sectionTitle}>Worker Mode</Text>
                <Text style={styles.onlineStatus}>
                  {isOnline ? 'Online — Seeing nearby jobs' : 'Offline'}
                </Text>
              </View>
              <Switch
                value={isOnline}
                onValueChange={toggleOnline}
                trackColor={{ false: Colors.border, true: Colors.success + '60' }}
                thumbColor={isOnline ? Colors.success : Colors.textMuted}
              />
            </View>

            {isOnline && (
              <>
                <Text style={styles.sectionTitle}>Nearby Jobs</Text>
                {nearbyJobs.length > 0 ? (
                  nearbyJobs.map((job) => (
                    <JobCard
                      key={job.id}
                      job={job}
                      onPress={() => router.push(`/worker/job-detail/${job.id}`)}
                      showAcceptButton
                      onAccept={() => router.push(`/worker/job-detail/${job.id}`)}
                    />
                  ))
                ) : (
                  <EmptyState
                    icon="location-outline"
                    title="No nearby jobs"
                    message="Pull down to refresh or check back soon"
                  />
                )}
              </>
            )}
          </>
        )}
      </ScrollView>
    </SafeAreaView>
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
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: 8,
    marginBottom: 24,
  },
  greeting: {
    fontSize: 24,
    fontWeight: '700',
    color: Colors.textPrimary,
  },
  tagline: {
    fontSize: 15,
    color: Colors.textSecondary,
    marginTop: 2,
  },
  logoBox: {
    width: 48,
    height: 48,
    borderRadius: 14,
    backgroundColor: Colors.primary + '12',
    alignItems: 'center',
    justifyContent: 'center',
  },
  logo: {
    fontSize: 24,
  },
  ctaCard: {
    backgroundColor: Colors.primary,
    borderRadius: 16,
    padding: 20,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  ctaContent: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 14,
    flex: 1,
  },
  ctaText: {
    flex: 1,
  },
  ctaTitle: {
    fontSize: 17,
    fontWeight: '700',
    color: Colors.white,
  },
  ctaSubtitle: {
    fontSize: 13,
    color: Colors.white + 'CC',
    marginTop: 2,
  },
  activeCard: {
    backgroundColor: Colors.white,
    borderRadius: 16,
    padding: 16,
    marginBottom: 20,
    borderWidth: 1,
    borderColor: Colors.primary + '30',
  },
  activeHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  activeLabel: {
    fontSize: 12,
    fontWeight: '700',
    color: Colors.primary,
    textTransform: 'uppercase',
    letterSpacing: 0.5,
  },
  activePlaceName: {
    fontSize: 16,
    fontWeight: '600',
    color: Colors.textPrimary,
  },
  activeAddress: {
    fontSize: 14,
    color: Colors.textSecondary,
    marginTop: 2,
  },
  activePayout: {
    fontSize: 18,
    fontWeight: '700',
    color: Colors.success,
    marginTop: 8,
  },
  workerToggle: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: Colors.white,
    borderRadius: 16,
    padding: 16,
    marginBottom: 20,
    borderWidth: 1,
    borderColor: Colors.border,
  },
  onlineStatus: {
    fontSize: 13,
    color: Colors.textSecondary,
    marginTop: 2,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginBottom: 12,
  },
});
