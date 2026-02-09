import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { colors, shadows } from '../theme/colors';
import ProgressBar from './ProgressBar';

export default function LessonCard({ lesson, onPress }) {
  // Fonction pour obtenir la couleur selon la difficulté
  const getDifficultyColor = (difficulty) => {
    return colors.difficulty[difficulty] || colors.difficulty.medium;
  };

  // Fonction pour obtenir le label de difficulté
  const getDifficultyLabel = (difficulty) => {
    const labels = {
      easy: 'Facile',
      medium: 'Moyen',
      hard: 'Difficile',
    };
    return labels[difficulty] || 'Moyen';
  };

  const progress = lesson.user_progress?.score || 0;
  const isCompleted = lesson.user_progress?.is_completed || false;

  return (
    <TouchableOpacity style={styles.card} onPress={onPress} activeOpacity={0.7}>
      {/* Header avec icône et titre */}
      <View style={styles.header}>
        <View style={styles.iconContainer}>
          <Ionicons name="book" size={24} color={colors.primary} />
        </View>
        <View style={styles.headerText}>
          <Text style={styles.title} numberOfLines={2}>
            {lesson.title}
          </Text>
          <Text style={styles.description} numberOfLines={1}>
            {lesson.description}
          </Text>
        </View>
        {isCompleted && (
          <Ionicons name="checkmark-circle" size={24} color={colors.success} />
        )}
      </View>

      {/* Metadata */}
      <View style={styles.meta}>
        <View style={styles.metaItem}>
          <Ionicons name="time-outline" size={16} color={colors.textSecondary} />
          <Text style={styles.metaText}>{lesson.estimated_duration} min</Text>
        </View>
        <View style={styles.metaItem}>
          <Ionicons name="create-outline" size={16} color={colors.textSecondary} />
          <Text style={styles.metaText}>{lesson.exercises_count} exercices</Text>
        </View>
        <View style={[styles.badge, { backgroundColor: getDifficultyColor(lesson.difficulty) }]}>
          <Text style={styles.badgeText}>{getDifficultyLabel(lesson.difficulty)}</Text>
        </View>
      </View>

      {/* Barre de progression si commencé */}
      {lesson.user_progress && (
        <View style={styles.progressContainer}>
          <ProgressBar progress={progress} />
        </View>
      )}
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.backgroundWhite,
    borderRadius: 16,
    padding: 16,
    marginBottom: 12,
    ...shadows.md,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginBottom: 12,
  },
  iconContainer: {
    width: 48,
    height: 48,
    backgroundColor: '#E8F1FF',
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 12,
  },
  headerText: {
    flex: 1,
  },
  title: {
    fontSize: 16,
    fontWeight: '600',
    color: colors.textPrimary,
    marginBottom: 4,
  },
  description: {
    fontSize: 14,
    color: colors.textSecondary,
  },
  meta: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    marginBottom: 12,
  },
  metaItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  metaText: {
    fontSize: 13,
    color: colors.textSecondary,
  },
  badge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
    marginLeft: 'auto',
  },
  badgeText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#FFF',
  },
  progressContainer: {
    marginTop: 8,
  },
});

