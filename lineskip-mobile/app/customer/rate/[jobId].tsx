import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
} from 'react-native';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { Colors } from '../../../src/constants/colors';
import { Button } from '../../../src/components/Button';
import { Input } from '../../../src/components/Input';
import { useJobsStore } from '../../../src/features/jobs/store';
import { paymentsApi } from '../../../src/features/payments/api';

export default function RateScreen() {
  const { jobId } = useLocalSearchParams<{ jobId: string }>();
  const router = useRouter();
  const { rateJob } = useJobsStore();

  const [stars, setStars] = useState(0);
  const [review, setReview] = useState('');
  const [tipDollars, setTipDollars] = useState('');
  const [loading, setLoading] = useState(false);

  const id = parseInt(jobId!);

  const handleSubmit = async () => {
    if (stars === 0) {
      Alert.alert('Rating required', 'Please select a star rating.');
      return;
    }

    setLoading(true);
    try {
      await rateJob(id, stars, review || undefined);

      // Add tip if specified
      const tipCents = Math.round(parseFloat(tipDollars || '0') * 100);
      if (tipCents > 0) {
        await paymentsApi.addTip(id, tipCents);
      }

      router.replace('/(tabs)/home');
    } catch (error: any) {
      Alert.alert('Error', 'Failed to submit rating');
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <View style={styles.content}>
        <View style={styles.header}>
          <Text style={styles.emoji}>🎉</Text>
          <Text style={styles.title}>Job Complete!</Text>
          <Text style={styles.subtitle}>How was your experience?</Text>
        </View>

        {/* Star Rating */}
        <View style={styles.starsRow}>
          {[1, 2, 3, 4, 5].map((n) => (
            <TouchableOpacity key={n} onPress={() => setStars(n)}>
              <Ionicons
                name={n <= stars ? 'star' : 'star-outline'}
                size={40}
                color={n <= stars ? Colors.warning : Colors.border}
              />
            </TouchableOpacity>
          ))}
        </View>

        <Input
          label="Review (optional)"
          placeholder="How was the service?"
          value={review}
          onChangeText={setReview}
          multiline
          numberOfLines={3}
          style={{ height: 80, textAlignVertical: 'top' }}
        />

        {/* Tip */}
        <Text style={styles.tipLabel}>Leave a tip (optional)</Text>
        <View style={styles.tipRow}>
          {['2', '5', '10'].map((amount) => (
            <TouchableOpacity
              key={amount}
              style={[
                styles.tipOption,
                tipDollars === amount && styles.tipSelected,
              ]}
              onPress={() =>
                setTipDollars(tipDollars === amount ? '' : amount)
              }
            >
              <Text
                style={[
                  styles.tipText,
                  tipDollars === amount && styles.tipTextSelected,
                ]}
              >
                ${amount}
              </Text>
            </TouchableOpacity>
          ))}
          <View style={styles.tipCustom}>
            <Text style={styles.tipDollar}>$</Text>
            <Input
              placeholder="Other"
              value={
                ['2', '5', '10'].includes(tipDollars) ? '' : tipDollars
              }
              onChangeText={setTipDollars}
              keyboardType="decimal-pad"
              containerStyle={{ flex: 1, marginBottom: 0 }}
            />
          </View>
        </View>

        <View style={styles.spacer} />

        <Button
          title="Submit"
          onPress={handleSubmit}
          loading={loading}
          size="lg"
        />

        <TouchableOpacity
          onPress={() => router.replace('/(tabs)/home')}
          style={styles.skipLink}
        >
          <Text style={styles.skipText}>Skip</Text>
        </TouchableOpacity>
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
    paddingTop: 32,
  },
  header: {
    alignItems: 'center',
    marginBottom: 28,
  },
  emoji: {
    fontSize: 48,
    marginBottom: 8,
  },
  title: {
    fontSize: 24,
    fontWeight: '800',
    color: Colors.textPrimary,
  },
  subtitle: {
    fontSize: 15,
    color: Colors.textSecondary,
    marginTop: 4,
  },
  starsRow: {
    flexDirection: 'row',
    justifyContent: 'center',
    gap: 8,
    marginBottom: 28,
  },
  tipLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: Colors.textPrimary,
    marginBottom: 10,
  },
  tipRow: {
    flexDirection: 'row',
    gap: 8,
    alignItems: 'center',
  },
  tipOption: {
    borderWidth: 1.5,
    borderColor: Colors.border,
    borderRadius: 10,
    paddingVertical: 10,
    paddingHorizontal: 16,
  },
  tipSelected: {
    borderColor: Colors.success,
    backgroundColor: Colors.success + '10',
  },
  tipText: {
    fontSize: 15,
    fontWeight: '600',
    color: Colors.textSecondary,
  },
  tipTextSelected: {
    color: Colors.success,
  },
  tipCustom: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  tipDollar: {
    fontSize: 16,
    fontWeight: '600',
    color: Colors.textPrimary,
  },
  spacer: {
    flex: 1,
  },
  skipLink: {
    alignItems: 'center',
    paddingVertical: 16,
  },
  skipText: {
    fontSize: 15,
    color: Colors.textMuted,
    fontWeight: '500',
  },
});
