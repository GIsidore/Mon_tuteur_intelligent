import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { colors, spacing } from '../theme/colors';

export default function ExerciseScreen({ route }) {
  const { lessonId, exercises } = route.params || {};

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Exercices</Text>
      <Text style={styles.subtitle}>
        Leçon: {lessonId ?? '-'} · Exercices: {exercises?.length ?? 0}
      </Text>
      <Text style={styles.subtitle}>Écran à venir (étape suivante).</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.backgroundLight,
    padding: spacing.lg,
    justifyContent: 'center',
    alignItems: 'center',
    gap: spacing.sm,
  },
  title: {
    fontSize: 22,
    fontWeight: '700',
    color: colors.textPrimary,
  },
  subtitle: {
    fontSize: 14,
    color: colors.textSecondary,
    textAlign: 'center',
  },
});

