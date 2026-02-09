import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { colors, spacing } from '../theme/colors';
import api from '../config/api';
import LessonCard from '../components/LessonCard';
import LoadingSpinner from '../components/LoadingSpinner';

export default function LessonListScreen({ route, navigation }) {
  const { subjectId, subjectName } = route.params;
  const [lessons, setLessons] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [filter, setFilter] = useState('all'); // all, easy, medium, hard

  useEffect(() => {
    navigation.setOptions({
      title: subjectName || 'Leçons',
    });
    fetchLessons();
  }, [subjectId, filter]);

  const fetchLessons = async () => {
    try {
      const params = { subject: subjectId };
      if (filter !== 'all') {
        params.difficulty = filter;
      }

      const response = await api.get('/lessons/', { params });
      setLessons(response.data.results || response.data);
    } catch (error) {
      console.error('Erreur chargement leçons:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    fetchLessons();
  };

  const renderFilterButton = (value, label, icon) => (
    <TouchableOpacity
      style={[styles.filterButton, filter === value && styles.filterButtonActive]}
      onPress={() => setFilter(value)}
    >
      <Ionicons
        name={icon}
        size={16}
        color={filter === value ? colors.primary : colors.textSecondary}
      />
      <Text style={[styles.filterText, filter === value && styles.filterTextActive]}>
        {label}
      </Text>
    </TouchableOpacity>
  );

  if (loading) {
    return <LoadingSpinner text="Chargement des leçons..." />;
  }

  return (
    <View style={styles.container}>
      {/* Filtres */}
      <View style={styles.filterContainer}>
        {renderFilterButton('all', 'Toutes', 'apps')}
        {renderFilterButton('easy', 'Facile', 'happy')}
        {renderFilterButton('medium', 'Moyen', 'flash')}
        {renderFilterButton('hard', 'Difficile', 'flame')}
      </View>

      {/* Liste des leçons */}
      <FlatList
        data={lessons}
        renderItem={({ item }) => (
          <LessonCard
            lesson={item}
            onPress={() => navigation.navigate('Lesson', { lessonId: item.id })}
          />
        )}
        keyExtractor={(item) => item.id.toString()}
        contentContainerStyle={styles.list}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
        showsVerticalScrollIndicator={false}
        ListEmptyComponent={() => (
          <View style={styles.emptyState}>
            <Ionicons name="book-outline" size={64} color={colors.textDisabled} />
            <Text style={styles.emptyText}>Aucune leçon disponible</Text>
            <Text style={styles.emptySubtext}>
              {filter !== 'all' ? 'Essaie un autre filtre' : 'Reviens bientôt !'}
            </Text>
          </View>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.backgroundLight,
  },
  filterContainer: {
    flexDirection: 'row',
    padding: spacing.md,
    gap: spacing.sm,
    backgroundColor: colors.backgroundWhite,
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },
  filterButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.sm,
    borderRadius: 20,
    backgroundColor: colors.grayLight,
    gap: 4,
  },
  filterButtonActive: {
    backgroundColor: colors.primaryLight20,
  },
  filterText: {
    fontSize: 14,
    color: colors.textSecondary,
    fontWeight: '500',
  },
  filterTextActive: {
    color: colors.primary,
    fontWeight: '600',
  },
  list: {
    padding: spacing.md,
  },
  emptyState: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingTop: spacing.xxl * 2,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: '600',
    color: colors.textPrimary,
    marginTop: spacing.md,
  },
  emptySubtext: {
    fontSize: 14,
    color: colors.textSecondary,
    marginTop: spacing.sm,
  },
});

