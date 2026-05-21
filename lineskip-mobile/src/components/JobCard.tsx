import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { Colors } from '../constants/colors';
import { NearbyJob } from '../types';
import { formatCentsShort } from '../utils/currency';
import { formatDistance } from '../utils/distance';
import { formatWaitTime, formatTimeAgo } from '../utils/time';
import { getLineTypeLabel } from '../utils/status';

interface JobCardProps {
  job: NearbyJob;
  onPress: () => void;
  onAccept?: () => void;
  showAcceptButton?: boolean;
}

export const JobCard: React.FC<JobCardProps> = ({
  job,
  onPress,
  onAccept,
  showAcceptButton = false,
}) => {
  return (
    <TouchableOpacity style={styles.card} onPress={onPress} activeOpacity={0.7}>
      <View style={styles.header}>
        <View style={styles.payoutBadge}>
          <Text style={styles.payoutText}>
            {formatCentsShort(job.worker_payout_cents)}
          </Text>
        </View>
        <Text style={styles.distance}>
          {formatDistance(job.distance_km)}
        </Text>
      </View>

      <Text style={styles.placeName} numberOfLines={1}>
        {job.place_name}
      </Text>

      <Text style={styles.address} numberOfLines={1}>
        {job.address}
      </Text>

      <View style={styles.details}>
        <View style={styles.detailItem}>
          <Ionicons name="time-outline" size={14} color={Colors.textSecondary} />
          <Text style={styles.detailText}>
            {formatWaitTime(job.estimated_wait_minutes)}
          </Text>
        </View>

        <View style={styles.detailItem}>
          <Ionicons name="pricetag-outline" size={14} color={Colors.textSecondary} />
          <Text style={styles.detailText}>
            {getLineTypeLabel(job.line_type)}
          </Text>
        </View>

        <Text style={styles.timeAgo}>{formatTimeAgo(job.created_at)}</Text>
      </View>

      {job.notes && (
        <Text style={styles.notes} numberOfLines={2}>
          {job.notes}
        </Text>
      )}

      {showAcceptButton && onAccept && (
        <TouchableOpacity style={styles.acceptButton} onPress={onAccept}>
          <Text style={styles.acceptText}>Accept</Text>
        </TouchableOpacity>
      )}
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: Colors.white,
    borderRadius: 16,
    padding: 16,
    marginBottom: 12,
    borderWidth: 1,
    borderColor: Colors.border,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  payoutBadge: {
    backgroundColor: Colors.success + '15',
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 8,
  },
  payoutText: {
    fontSize: 18,
    fontWeight: '700',
    color: Colors.success,
  },
  distance: {
    fontSize: 14,
    color: Colors.textSecondary,
    fontWeight: '500',
  },
  placeName: {
    fontSize: 16,
    fontWeight: '600',
    color: Colors.textPrimary,
    marginBottom: 2,
  },
  address: {
    fontSize: 14,
    color: Colors.textSecondary,
    marginBottom: 10,
  },
  details: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  detailItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  detailText: {
    fontSize: 13,
    color: Colors.textSecondary,
  },
  timeAgo: {
    fontSize: 12,
    color: Colors.textMuted,
    marginLeft: 'auto',
  },
  notes: {
    fontSize: 13,
    color: Colors.textSecondary,
    marginTop: 8,
    fontStyle: 'italic',
  },
  acceptButton: {
    backgroundColor: Colors.primary,
    borderRadius: 10,
    paddingVertical: 10,
    alignItems: 'center',
    marginTop: 12,
  },
  acceptText: {
    color: Colors.white,
    fontSize: 15,
    fontWeight: '600',
  },
});
