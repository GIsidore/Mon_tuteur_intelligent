import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  RefreshControl,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { colors, spacing, shadows, typography, radius } from '../theme/colors';
import { useAuthStore } from '../store/authStore';
import api from '../config/api';
import LoadingSpinner from '../components/LoadingSpinner';
import ProgressBar from '../components/ProgressBar';

export default function HomeScreen({ navigation }) {
  const { user } = useAuthStore();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const fetchDashboard = async () => {
    try {
      const response = await api.get('/progress/');
      setStats(response.data);
    } catch (error) {
      console.error('Erreur chargement dashboard:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchDashboard();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchDashboard();
  };

  if (loading) {
    return <LoadingSpinner text="Chargement du tableau de bord..." />;
  }

  const overallStats = stats?.overall_stats || {};
  const recentActivity = stats?.recent_activity || [];

  return (
    <ScrollView
      style={styles.container}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
      showsVerticalScrollIndicator={false}
    >
      {/* Header avec dégradé */}
      <View style={styles.header}>
        <View style={styles.headerContent}>
          <View>
            <Text style={styles.greeting}>Bonjour 👋</Text>
            <Text style={styles.username}>{user?.username || 'Élève'}</Text>
            <Text style={styles.subtitle}>Prêt à apprendre aujourd'hui ?</Text>
          </View>
          
          {/* Streak badge */}
          <View style={styles.streakBadge}>
            <View style={styles.streakIconContainer}>
              <Ionicons name="flame" size={28} color={colors.warning} />
            </View>
            <Text style={styles.streakNumber}>{user?.streak_days || 0}</Text>
            <Text style={styles.streakLabel}>jours</Text>
          </View>
        </View>
      </View>

      <View style={styles.content}>
        {/* Statistiques principales */}
        <View style={styles.statsContainer}>
          <View style={styles.statCard}>
            <View style={[styles.statIconContainer, { backgroundColor: colors.primary + '15' }]}>
              <Ionicons name="book" size={24} color={colors.primary} />
            </View>
            <Text style={styles.statValue}>{overallStats.lessons_completed || 0}</Text>
            <Text style={styles.statLabel}>Leçons terminées</Text>
          </View>

          <View style={styles.statCard}>
            <View style={[styles.statIconContainer, { backgroundColor: colors.success + '15' }]}>
              <Ionicons name="checkmark-circle" size={24} color={colors.success} />
            </View>
            <Text style={styles.statValue}>{overallStats.exercises_completed || 0}</Text>
            <Text style={styles.statLabel}>Exercices réussis</Text>
          </View>

          <View style={styles.statCard}>
            <View style={[styles.statIconContainer, { backgroundColor: colors.warning + '15' }]}>
              <Ionicons name="trophy" size={24} color={colors.warning} />
            </View>
            <Text style={styles.statValue}>{overallStats.average_score || 0}%</Text>
            <Text style={styles.statLabel}>Score moyen</Text>
          </View>
        </View>

        {/* Progression globale */}
        <View style={styles.progressCard}>
          <View style={styles.progressHeader}>
            <Text style={styles.cardTitle}>Ma progression</Text>
            <Text style={styles.progressPercentage}>
              {overallStats.progress_percentage || 0}%
            </Text>
          </View>
          <ProgressBar 
            progress={overallStats.progress_percentage || 0} 
            showPercentage={false}
            color={colors.success}
            height={12}
          />
          <Text style={styles.progressSubtext}>
            {overallStats.lessons_completed || 0} / {overallStats.total_lessons || 0} leçons complétées
          </Text>
        </View>

        {/* Actions rapides */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Actions rapides</Text>
          <View style={styles.actionsGrid}>
            <TouchableOpacity
              style={styles.actionCard}
              onPress={() => navigation.navigate('Subjects')}
              activeOpacity={0.7}
            >
              <View style={[styles.actionIconBg, { backgroundColor: colors.primary + '15' }]}>
                <Ionicons name="library" size={32} color={colors.primary} />
              </View>
              <Text style={styles.actionText}>Explorer</Text>
              <Text style={styles.actionSubtext}>les matières</Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={styles.actionCard}
              onPress={() => navigation.navigate('Progress')}
              activeOpacity={0.7}
            >
              <View style={[styles.actionIconBg, { backgroundColor: colors.info + '15' }]}>
                <Ionicons name="analytics" size={32} color={colors.info} />
              </View>
              <Text style={styles.actionText}>Mes stats</Text>
              <Text style={styles.actionSubtext}>détaillées</Text>
            </TouchableOpacity>
          </View>
        </View>

        {/* Activité récente */}
        {recentActivity.length > 0 && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Activité récente</Text>
            {recentActivity.slice(0, 3).map((activity, index) => (
              <View key={index} style={styles.activityCard}>
                <View style={styles.activityLeft}>
                  <View style={styles.activityIconContainer}>
                    <Ionicons name="checkmark-circle" size={24} color={colors.success} />
                  </View>
                  <View style={styles.activityContent}>
                    <Text style={styles.activityTitle} numberOfLines={1}>
                      {activity.lesson_title}
                    </Text>
                    <Text style={styles.activitySubject}>{activity.subject}</Text>
                  </View>
                </View>
                <View style={styles.activityRight}>
                  <Text style={styles.activityScore}>{activity.score}%</Text>
                </View>
              </View>
            ))}
          </View>
        )}

        <View style={{ height: spacing.xxxl }} />
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.backgroundSecondary,
  },
  header: {
    backgroundColor: colors.backgroundPrimary,
    paddingTop: 60,
    paddingBottom: spacing.xl,
    paddingHorizontal: spacing.lg,
    borderBottomLeftRadius: radius.xxl,
    borderBottomRightRadius: radius.xxl,
    ...shadows.sm,
  },
  headerContent: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
  },
  greeting: {
    fontSize: typography.size.base,
    color: colors.textSecondary,
    marginBottom: spacing.xs,
  },
  username: {
    fontSize: typography.size.xxxl,
    fontWeight: typography.weight.bold,
    color: colors.textPrimary,
    marginBottom: spacing.xs,
  },
  subtitle: {
    fontSize: typography.size.sm,
    color: colors.textSecondary,
  },
  streakBadge: {
    alignItems: 'center',
    backgroundColor: colors.warning + '10',
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.md,
    borderRadius: radius.lg,
    borderWidth: 2,
    borderColor: colors.warning + '20',
  },
  streakIconContainer: {
    marginBottom: spacing.xs,
  },
  streakNumber: {
    fontSize: typography.size.xxl,
    fontWeight: typography.weight.bold,
    color: colors.warning,
  },
  streakLabel: {
    fontSize: typography.size.xs,
    color: colors.textSecondary,
    fontWeight: typography.weight.medium,
  },
  content: {
    padding: spacing.lg,
  },
  statsContainer: {
    flexDirection: 'row',
    gap: spacing.md,
    marginBottom: spacing.lg,
  },
  statCard: {
    flex: 1,
    backgroundColor: colors.backgroundPrimary,
    padding: spacing.lg,
    borderRadius: radius.lg,
    alignItems: 'center',
    ...shadows.sm,
  },
  statIconContainer: {
    width: 48,
    height: 48,
    borderRadius: radius.round,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: spacing.md,
  },
  statValue: {
    fontSize: typography.size.xxl,
    fontWeight: typography.weight.bold,
    color: colors.textPrimary,
    marginBottom: spacing.xs,
  },
  statLabel: {
    fontSize: typography.size.xs,
    color: colors.textSecondary,
    textAlign: 'center',
    fontWeight: typography.weight.medium,
  },
  progressCard: {
    backgroundColor: colors.backgroundPrimary,
    padding: spacing.xl,
    borderRadius: radius.lg,
    marginBottom: spacing.lg,
    ...shadows.sm,
  },
  progressHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: spacing.md,
  },
  cardTitle: {
    fontSize: typography.size.lg,
    fontWeight: typography.weight.bold,
    color: colors.textPrimary,
  },
  progressPercentage: {
    fontSize: typography.size.xl,
    fontWeight: typography.weight.bold,
    color: colors.success,
  },
  progressSubtext: {
    fontSize: typography.size.sm,
    color: colors.textSecondary,
    marginTop: spacing.md,
  },
  section: {
    marginBottom: spacing.xl,
  },
  sectionTitle: {
    fontSize: typography.size.lg,
    fontWeight: typography.weight.bold,
    color: colors.textPrimary,
    marginBottom: spacing.lg,
  },
  actionsGrid: {
    flexDirection: 'row',
    gap: spacing.md,
  },
  actionCard: {
    flex: 1,
    backgroundColor: colors.backgroundPrimary,
    padding: spacing.xl,
    borderRadius: radius.lg,
    alignItems: 'center',
    ...shadows.sm,
  },
  actionIconBg: {
    width: 64,
    height: 64,
    borderRadius: radius.round,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: spacing.md,
  },
  actionText: {
    fontSize: typography.size.base,
    fontWeight: typography.weight.bold,
    color: colors.textPrimary,
    marginBottom: spacing.xs,
  },
  actionSubtext: {
    fontSize: typography.size.sm,
    color: colors.textSecondary,
  },
  activityCard: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: colors.backgroundPrimary,
    padding: spacing.lg,
    borderRadius: radius.lg,
    marginBottom: spacing.md,
    ...shadows.sm,
  },
  activityLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  activityIconContainer: {
    marginRight: spacing.md,
  },
  activityContent: {
    flex: 1,
  },
  activityTitle: {
    fontSize: typography.size.base,
    fontWeight: typography.weight.semibold,
    color: colors.textPrimary,
    marginBottom: spacing.xs,
  },
  activitySubject: {
    fontSize: typography.size.sm,
    color: colors.textSecondary,
  },
  activityRight: {
    marginLeft: spacing.md,
  },
  activityScore: {
    fontSize: typography.size.lg,
    fontWeight: typography.weight.bold,
    color: colors.success,
  },
});

