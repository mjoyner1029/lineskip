import React from 'react';
import { View, Text, StyleSheet, Image } from 'react-native';
import { useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Button } from '../../src/components/Button';
import { Colors } from '../../src/constants/colors';

export default function WelcomeScreen() {
  const router = useRouter();

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.content}>
        <View style={styles.hero}>
          <View style={styles.logoContainer}>
            <Text style={styles.logoIcon}>⏳</Text>
          </View>
          <Text style={styles.appName}>LineSkip</Text>
          <Text style={styles.tagline}>Buy your time back.</Text>
        </View>

        <View style={styles.features}>
          <FeatureItem
            emoji="📍"
            title="Request a line holder"
            description="Someone nearby waits in line for you"
          />
          <FeatureItem
            emoji="💰"
            title="Earn money"
            description="Accept nearby line-waiting jobs"
          />
          <FeatureItem
            emoji="📸"
            title="Live tracking & proof"
            description="GPS tracking, photo check-ins, real-time updates"
          />
        </View>
      </View>

      <View style={styles.buttons}>
        <Button
          title="Create Account"
          onPress={() => router.push('/(auth)/signup')}
          variant="primary"
          size="lg"
        />
        <Button
          title="Log In"
          onPress={() => router.push('/(auth)/login')}
          variant="outline"
          size="lg"
        />
      </View>
    </SafeAreaView>
  );
}

function FeatureItem({
  emoji,
  title,
  description,
}: {
  emoji: string;
  title: string;
  description: string;
}) {
  return (
    <View style={styles.featureItem}>
      <Text style={styles.featureEmoji}>{emoji}</Text>
      <View style={styles.featureText}>
        <Text style={styles.featureTitle}>{title}</Text>
        <Text style={styles.featureDescription}>{description}</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.white,
    paddingHorizontal: 24,
  },
  content: {
    flex: 1,
    justifyContent: 'center',
  },
  hero: {
    alignItems: 'center',
    marginBottom: 48,
  },
  logoContainer: {
    width: 80,
    height: 80,
    borderRadius: 24,
    backgroundColor: Colors.primary + '12',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 16,
  },
  logoIcon: {
    fontSize: 40,
  },
  appName: {
    fontSize: 36,
    fontWeight: '800',
    color: Colors.secondary,
    letterSpacing: -1,
  },
  tagline: {
    fontSize: 18,
    color: Colors.textSecondary,
    marginTop: 6,
    fontWeight: '500',
  },
  features: {
    gap: 20,
  },
  featureItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 14,
  },
  featureEmoji: {
    fontSize: 28,
    width: 44,
    textAlign: 'center',
  },
  featureText: {
    flex: 1,
  },
  featureTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: Colors.textPrimary,
  },
  featureDescription: {
    fontSize: 14,
    color: Colors.textSecondary,
    marginTop: 2,
  },
  buttons: {
    gap: 12,
    paddingBottom: 24,
  },
});
