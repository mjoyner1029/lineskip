import React, { useState, useEffect, useCallback } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  KeyboardAvoidingView,
  Platform,
  ActivityIndicator,
  Switch,
} from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { Colors } from '../../src/constants/colors';
import { Button } from '../../src/components/Button';
import { Input } from '../../src/components/Input';
import { MapPreview } from '../../src/components/MapPreview';
import { useJobsStore } from '../../src/features/jobs/store';
import { jobsApi } from '../../src/features/jobs/api';
import { getCurrentLocation } from '../../src/services/location';
import { formatCents, formatCentsShort } from '../../src/utils/currency';
import { LineType, PriceEstimate } from '../../src/types';
import { Config } from '../../src/constants/config';

const LINE_TYPES: { value: LineType; label: string; emoji: string }[] = [
  { value: 'dmv', label: 'DMV', emoji: '🏛️' },
  { value: 'restaurant', label: 'Restaurant', emoji: '🍽️' },
  { value: 'event', label: 'Event', emoji: '🎫' },
  { value: 'retail', label: 'Retail', emoji: '🛍️' },
  { value: 'other', label: 'Other', emoji: '📍' },
];

const WAIT_OPTIONS = [15, 30, 45, 60, 90, 120];

export default function CreateRequestScreen() {
  const router = useRouter();
  const { createJob } = useJobsStore();

  const [placeName, setPlaceName] = useState('');
  const [address, setAddress] = useState('');
  const [lat, setLat] = useState<number>(Config.DEFAULT_LAT);
  const [lng, setLng] = useState<number>(Config.DEFAULT_LNG);
  const [lineType, setLineType] = useState<LineType>('dmv');
  const [notes, setNotes] = useState('');
  const [waitMinutes, setWaitMinutes] = useState(30);
  const [arrivalEta, setArrivalEta] = useState('');
  const [isPriority, setIsPriority] = useState(false);
  const [loading, setLoading] = useState(false);

  // Dynamic pricing state
  const [estimate, setEstimate] = useState<PriceEstimate | null>(null);
  const [estimateLoading, setEstimateLoading] = useState(false);

  // Fetch location on mount
  useEffect(() => {
    (async () => {
      const loc = await getCurrentLocation();
      if (loc) {
        setLat(loc.lat);
        setLng(loc.lng);
      }
    })();
  }, []);

  // Fetch price estimate whenever line type, wait time, or priority changes
  const fetchEstimate = useCallback(async () => {
    setEstimateLoading(true);
    try {
      const res = await jobsApi.estimate(lineType, waitMinutes, 0, isPriority);
      if (res.data.data) {
        setEstimate(res.data.data);
      }
    } catch {
      // Silently fall back — estimate will show as unavailable
      setEstimate(null);
    } finally {
      setEstimateLoading(false);
    }
  }, [lineType, waitMinutes, isPriority]);

  useEffect(() => {
    fetchEstimate();
  }, [fetchEstimate]);

  const handleContinue = () => {
    if (!placeName.trim()) {
      Alert.alert('Missing info', 'Please enter the place name.');
      return;
    }
    if (!address.trim()) {
      Alert.alert('Missing info', 'Please enter the address.');
      return;
    }
    if (!estimate) {
      Alert.alert('Pricing unavailable', 'Unable to calculate pricing. Please try again.');
      return;
    }

    router.push({
      pathname: '/customer/payment',
      params: {
        placeName: placeName.trim(),
        address: address.trim(),
        lat: lat.toString(),
        lng: lng.toString(),
        lineType,
        notes: notes.trim(),
        waitMinutes: waitMinutes.toString(),
        workerPayoutCents: estimate.worker_payout_cents.toString(),
        platformFeeCents: estimate.platform_fee_cents.toString(),
        totalCents: estimate.total_cents.toString(),
        timeOfDayLabel: estimate.time_of_day_label,
        isPriority: isPriority ? '1' : '0',
        arrivalEta: arrivalEta.trim(),
      },
    });
  };

  return (
    <KeyboardAvoidingView
      style={{ flex: 1 }}
      behavior={Platform.OS === 'ios' ? 'padding' : undefined}
    >
      <ScrollView
        style={styles.container}
        contentContainerStyle={styles.scroll}
        keyboardShouldPersistTaps="handled"
      >
        <Text style={styles.title}>Create Request</Text>

        <MapPreview lat={lat} lng={lng} height={160} />

        <Input
          label="Place Name"
          placeholder="Oakland DMV"
          value={placeName}
          onChangeText={setPlaceName}
          containerStyle={{ marginTop: 20 }}
        />

        <Input
          label="Address"
          placeholder="123 Main St, Oakland, CA"
          value={address}
          onChangeText={setAddress}
        />

        {/* Line Type */}
        <Text style={styles.fieldLabel}>Line Type</Text>
        <View style={styles.typeGrid}>
          {LINE_TYPES.map((lt) => (
            <TouchableOpacity
              key={lt.value}
              style={[
                styles.typeOption,
                lineType === lt.value && styles.typeSelected,
              ]}
              onPress={() => setLineType(lt.value)}
            >
              <Text style={styles.typeEmoji}>{lt.emoji}</Text>
              <Text
                style={[
                  styles.typeLabel,
                  lineType === lt.value && styles.typeLabelSelected,
                ]}
              >
                {lt.label}
              </Text>
            </TouchableOpacity>
          ))}
        </View>

        <Input
          label="Notes"
          placeholder="e.g. Need someone inside near the front door"
          value={notes}
          onChangeText={setNotes}
          multiline
          numberOfLines={3}
          style={{ height: 80, textAlignVertical: 'top' }}
        />

        {/* Wait Time */}
        <Text style={styles.fieldLabel}>Estimated Wait</Text>
        <View style={styles.waitGrid}>
          {WAIT_OPTIONS.map((min) => (
            <TouchableOpacity
              key={min}
              style={[
                styles.waitOption,
                waitMinutes === min && styles.waitSelected,
              ]}
              onPress={() => setWaitMinutes(min)}
            >
              <Text
                style={[
                  styles.waitText,
                  waitMinutes === min && styles.waitTextSelected,
                ]}
              >
                {min < 60 ? `${min} min` : `${min / 60}h`}
              </Text>
            </TouchableOpacity>
          ))}
        </View>

        {/* Speed Priority */}
        <View style={styles.priorityRow}>
          <View style={{ flex: 1 }}>
            <Text style={styles.priorityTitle}>Speed Priority</Text>
            <Text style={styles.priorityDesc}>
              Boost payout by $8 so workers accept faster
            </Text>
          </View>
          <Switch
            value={isPriority}
            onValueChange={setIsPriority}
            trackColor={{ false: Colors.border, true: Colors.primary + '60' }}
            thumbColor={isPriority ? Colors.primary : '#f4f3f4'}
          />
        </View>

        {/* Dynamic Price Preview */}
        <Text style={styles.fieldLabel}>Estimated Price</Text>
        <View style={styles.priceCard}>
          {estimateLoading ? (
            <ActivityIndicator size="small" color={Colors.primary} />
          ) : estimate ? (
            <>
              {estimate.breakdown.map((item, idx) => (
                <View key={idx} style={styles.breakdownRow}>
                  <Text style={styles.breakdownLabel}>{item.label}</Text>
                  <Text style={styles.breakdownValue}>
                    {item.cents > 0 ? `+${formatCentsShort(item.cents)}` : 'Included'}
                  </Text>
                </View>
              ))}
              <View style={styles.priceDivider} />
              <View style={styles.breakdownRow}>
                <Text style={styles.breakdownLabel}>Worker payout</Text>
                <Text style={styles.breakdownValueBold}>
                  {formatCents(estimate.worker_payout_cents)}
                </Text>
              </View>
              <View style={styles.breakdownRow}>
                <Text style={styles.breakdownLabel}>Service fee</Text>
                <Text style={styles.breakdownValue}>
                  {formatCents(estimate.platform_fee_cents)}
                </Text>
              </View>
              <View style={styles.priceDivider} />
              <View style={styles.breakdownRow}>
                <Text style={styles.totalLabel}>You pay</Text>
                <Text style={styles.totalValue}>
                  {formatCents(estimate.total_cents)}
                </Text>
              </View>
              {estimate.time_of_day_label !== 'Standard' && (
                <View style={styles.surgeNotice}>
                  <Ionicons name="flash" size={14} color={Colors.warning} />
                  <Text style={styles.surgeText}>
                    {estimate.time_of_day_label} pricing ({estimate.time_of_day_multiplier}x)
                  </Text>
                </View>
              )}
            </>
          ) : (
            <Text style={styles.priceUnavailable}>
              Unable to load pricing — tap a wait time above
            </Text>
          )}
        </View>

        {/* Arrival ETA */}
        <Input
          label="Your Arrival ETA (optional)"
          placeholder="e.g. 45 min"
          value={arrivalEta}
          onChangeText={setArrivalEta}
          containerStyle={{ marginTop: 16 }}
        />

        <Button
          title={
            estimate
              ? `Continue — ${formatCents(estimate.total_cents)}`
              : 'Continue to Payment'
          }
          onPress={handleContinue}
          disabled={estimateLoading || !estimate}
          size="lg"
          style={{ marginTop: 12, marginBottom: 32 }}
        />
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.white,
  },
  scroll: {
    paddingHorizontal: 20,
    paddingTop: 16,
    paddingBottom: 40,
  },
  title: {
    fontSize: 24,
    fontWeight: '800',
    color: Colors.textPrimary,
    marginBottom: 16,
  },
  fieldLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: Colors.textPrimary,
    marginBottom: 10,
  },
  typeGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginBottom: 20,
  },
  typeOption: {
    borderWidth: 1.5,
    borderColor: Colors.border,
    borderRadius: 12,
    paddingVertical: 10,
    paddingHorizontal: 14,
    alignItems: 'center',
    flexDirection: 'row',
    gap: 6,
  },
  typeSelected: {
    borderColor: Colors.primary,
    backgroundColor: Colors.primary + '08',
  },
  typeEmoji: {
    fontSize: 16,
  },
  typeLabel: {
    fontSize: 13,
    fontWeight: '500',
    color: Colors.textSecondary,
  },
  typeLabelSelected: {
    color: Colors.primary,
    fontWeight: '600',
  },
  waitGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginBottom: 20,
  },
  waitOption: {
    width: '30%',
    flexGrow: 1,
    borderWidth: 1.5,
    borderColor: Colors.border,
    borderRadius: 10,
    paddingVertical: 12,
    alignItems: 'center',
  },
  waitSelected: {
    borderColor: Colors.primary,
    backgroundColor: Colors.primary + '08',
  },
  waitText: {
    fontSize: 14,
    fontWeight: '500',
    color: Colors.textSecondary,
  },
  waitTextSelected: {
    color: Colors.primary,
    fontWeight: '600',
  },
  // ---- Priority Toggle ----
  priorityRow: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: Colors.background,
    borderRadius: 14,
    padding: 16,
    marginBottom: 20,
    gap: 12,
  },
  priorityTitle: {
    fontSize: 15,
    fontWeight: '600',
    color: Colors.textPrimary,
    marginBottom: 2,
  },
  priorityDesc: {
    fontSize: 12,
    color: Colors.textSecondary,
    lineHeight: 16,
  },
  // ---- Price Preview Card ----
  priceCard: {
    backgroundColor: Colors.background,
    borderRadius: 14,
    padding: 16,
    marginBottom: 8,
  },
  breakdownRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 6,
  },
  breakdownLabel: {
    fontSize: 14,
    color: Colors.textSecondary,
  },
  breakdownValue: {
    fontSize: 14,
    fontWeight: '500',
    color: Colors.textPrimary,
  },
  breakdownValueBold: {
    fontSize: 14,
    fontWeight: '700',
    color: Colors.textPrimary,
  },
  priceDivider: {
    height: 1,
    backgroundColor: Colors.border,
    marginVertical: 10,
  },
  totalLabel: {
    fontSize: 16,
    fontWeight: '700',
    color: Colors.textPrimary,
  },
  totalValue: {
    fontSize: 16,
    fontWeight: '700',
    color: Colors.primary,
  },
  surgeNotice: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    marginTop: 10,
    backgroundColor: Colors.warning + '12',
    borderRadius: 8,
    paddingHorizontal: 10,
    paddingVertical: 6,
  },
  surgeText: {
    fontSize: 12,
    fontWeight: '600',
    color: Colors.warning,
  },
  priceUnavailable: {
    fontSize: 13,
    color: Colors.textMuted,
    textAlign: 'center',
    paddingVertical: 8,
  },
});
