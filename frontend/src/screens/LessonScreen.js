import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { colors, spacing, shadows } from '../theme/colors';
import api from '../config/api';
import CustomButton from '../components/CustomButton';
import LoadingSpinner from '../components/LoadingSpinner';
import ProgressBar from '../components/ProgressBar';

export default function LessonScreen({ route, navigation }) {
  const { lessonId } = route.params;
  const [lesson, setLesson] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchLesson();
  }, [lessonId]);

  const fetchLesson = async () => {
    try {
      const response = await api.get(`/lessons/${lessonId}/`);
      setLesson(response.data);
      navigation.setOptions({
        title: response.data.title,
      });
    } catch (error) {
      console.error('Erreur chargement leçon:', error);
      Alert.alert('Erreur', 'Impossible de charger la leçon');
    } finally {
      setLoading(false);
    }
  };

  const startExercises = () => {
    if (lesson.exercises.length > 0) {
      navigation.navigate('Exercise', {
        lessonId: lesson.id,
        exercises: lesson.exercises,
      });
    } else {
      Alert.alert('Info', 'Aucun exercice disponible pour cette leçon');
    }
  };

  const getDifficultyColor = (difficulty) => {
    return colors.difficulty[difficulty] || colors.difficulty.medium;
  };

  const getDifficultyLabel = (difficulty) => {
    const labels = { easy: 'Facile', medium: 'Moyen', hard: 'Difficile' };
    return labels[difficulty] || 'Moyen';
  };

  if (loading) {
    return <LoadingSpinner text="Chargement de la leçon..." />;
  }

  if (!lesson) {
    return (
      <View style={styles.errorContainer}>
        <Ionicons name="alert-circle-outline" size={64} color={colors.error} />
        <Text style={styles.errorText}>Leçon introuvable</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <ScrollView style={styles.scrollView} showsVerticalScrollIndicator={false}>
        {/* Header */}
        <View style={styles.header}>
          <View style={styles.badges}>
            <View style={styles.badge}>
              <Ionicons name="book" size={16} color={colors.primary} />
              <Text style={styles.badgeText}>{lesson.subject.name}</Text>
            </View>
            <View
              style={[
                styles.badge,
                { backgroundColor: getDifficultyColor(lesson.difficulty) + '33' },
              ]}
            >
              <Text
                style={[
                  styles.badgeText,
                  { color: getDifficultyColor(lesson.difficulty) },
                ]}
              >
                {getDifficultyLabel(lesson.difficulty)}
              </Text>
            </View>
          </View>

          <View style={styles.meta}>
            <View style={styles.metaItem}>
              <Ionicons
                name="time-outline"
                size={20}
                color={colors.textSecondary}
              />
              <Text style={styles.metaText}>{lesson.estimated_duration} min</Text>
            </View>
            <View style={styles.metaItem}>
              <Ionicons
                name="create-outline"
                size={20}
                color={colors.textSecondary}
              />
              <Text style={styles.metaText}>{lesson.exercises.length} exercices</Text>
            </View>
          </View>

          {/* Progression si commencée */}
          {lesson.user_progress && (
            <View style={styles.progressCard}>
              <View style={styles.progressHeader}>
                <Text style={styles.progressTitle}>Ta progression</Text>
                <Text style={styles.progressStatus}>
                  {lesson.user_progress.status === 'mastered'
                    ? '⭐ Maîtrisé'
                    : lesson.user_progress.status === 'completed'
                      ? '✓ Terminé'
                      : lesson.user_progress.status === 'in_progress'
                        ? '📖 En cours'
                        : '🆕 Nouveau'}
                </Text>
              </View>
              <ProgressBar progress={lesson.user_progress.score} />
              <Text style={styles.progressMeta}>
                {lesson.user_progress.attempts} tentative(s) ·
                {Math.round(lesson.user_progress.time_spent / 60)} min passées
              </Text>
            </View>
          )}
        </View>

        {/* Contenu */}
        <View style={styles.content}>
          <Text style={styles.sectionTitle}>Objectifs</Text>
          <Text style={styles.description}>{lesson.description}</Text>

          <Text style={styles.sectionTitle}>Contenu de la leçon</Text>
          <Text style={styles.lessonContent}>{lesson.content}</Text>

          {/* Prérequis */}
          {lesson.prerequisites?.length > 0 && (
            <>
              <Text style={styles.sectionTitle}>Prérequis</Text>
              {lesson.prerequisites.map((prereq) => (
                <View key={prereq.id} style={styles.prerequisite}>
                  <Ionicons
                    name="checkmark-circle"
                    size={20}
                    color={colors.success}
                  />
                  <Text style={styles.prerequisiteText}>{prereq.title}</Text>
                </View>
              ))}
            </>
          )}

          {/* Info exercices */}
          <View style={styles.exerciseInfo}>
            <Ionicons name="create" size={24} color={colors.primary} />
            <View style={styles.exerciseInfoContent}>
              <Text style={styles.exerciseInfoTitle}>
                {lesson.exercises.length} exercices disponibles
              </Text>
              <Text style={styles.exerciseInfoText}>
                Prêt à tester tes connaissances ?
              </Text>
            </View>
          </View>
        </View>

        <View style={{ height: spacing.xxl }} />
      </ScrollView>

      {/* Footer avec bouton */}
      <View style={styles.footer}>
        <CustomButton
          title="Commencer les exercices"
          onPress={startExercises}
          disabled={lesson.exercises.length === 0}
          icon={<Ionicons name="play" size={20} color="#FFF" />}
        />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.backgroundLight,
  },
  scrollView: {
    flex: 1,
  },
  header: {
    padding: spacing.lg,
    backgroundColor: colors.backgroundWhite,
  },
  badges: {
    flexDirection: 'row',
    gap: spacing.sm,
    marginBottom: spacing.md,
  },
  badge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: colors.primaryLight20,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.sm,
    borderRadius: 8,
    gap: 4,
  },
  badgeText: {
    fontSize: 13,
    fontWeight: '600',
    color: colors.primary,
  },
  meta: {
    flexDirection: 'row',
    gap: spacing.md,
    marginBottom: spacing.md,
  },
  metaItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  metaText: {
    fontSize: 14,
    color: colors.textSecondary,
  },
  progressCard: {
    backgroundColor: colors.grayLight,
    padding: spacing.md,
    borderRadius: 12,
    marginTop: spacing.sm,
  },
  progressHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: spacing.sm,
  },
  progressTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: colors.textPrimary,
  },
  progressStatus: {
    fontSize: 13,
    color: colors.textSecondary,
  },
  progressMeta: {
    fontSize: 12,
    color: colors.textSecondary,
    marginTop: spacing.sm,
  },
  content: {
    padding: spacing.lg,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: colors.textPrimary,
    marginTop: spacing.md,
    marginBottom: spacing.md,
  },
  description: {
    fontSize: 15,
    color: colors.textSecondary,
    lineHeight: 22,
    marginBottom: spacing.md,
  },
  lessonContent: {
    fontSize: 15,
    color: colors.textPrimary,
    lineHeight: 24,
    marginBottom: spacing.md,
  },
  prerequisite: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.sm,
    marginBottom: spacing.sm,
    padding: spacing.sm,
    backgroundColor: colors.successLight10,
    borderRadius: 8,
  },
  prerequisiteText: {
    fontSize: 15,
    color: colors.textPrimary,
  },
  exerciseInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: colors.primaryLight10,
    padding: spacing.md,
    borderRadius: 12,
    gap: spacing.md,
    marginTop: spacing.lg,
  },
  exerciseInfoContent: {
    flex: 1,
  },
  exerciseInfoTitle: {
    fontSize: 15,
    fontWeight: '600',
    color: colors.primary,
    marginBottom: 2,
  },
  exerciseInfoText: {
    fontSize: 13,
    color: colors.primaryDark,
  },
  footer: {
    padding: spacing.lg,
    backgroundColor: colors.backgroundWhite,
    borderTopWidth: 1,
    borderTopColor: colors.border,
    ...shadows.lg,
  },
  errorContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: spacing.xl,
  },
  errorText: {
    fontSize: 16,
    color: colors.textPrimary,
    marginTop: spacing.md,
  },
});

