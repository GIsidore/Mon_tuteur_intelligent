import { Platform } from 'react-native';

export const colors = {
  // Couleurs primaires - Palette moderne
  primary: '#4A90E2',
  primaryDark: '#357ABD',
  primaryLight: '#6BA3E8',
  primaryLighter: '#E8F4FD',
  
  // Couleurs secondaires
  secondary: '#7B68EE',
  secondaryDark: '#5D4FC4',
  secondaryLight: '#9B89F4',
  
  // Succès (vert vibrant)
  success: '#10B981',
  successDark: '#059669',
  successLight: '#34D399',
  successLighter: '#D1FAE5',
  
  // Warning (orange chaleureux)
  warning: '#F59E0B',
  warningDark: '#D97706',
  warningLight: '#FBBF24',
  warningLighter: '#FEF3C7',
  
  // Erreur (rouge doux)
  error: '#EF4444',
  errorDark: '#DC2626',
  errorLight: '#F87171',
  errorLighter: '#FEE2E2',
  
  // Info (bleu cyan)
  info: '#06B6D4',
  infoDark: '#0891B2',
  infoLight: '#22D3EE',
  infoLighter: '#CFFAFE',
  
  // Couleurs neutres (design moderne)
  white: '#FFFFFF',
  black: '#000000',
  
  gray50: '#F9FAFB',
  gray100: '#F3F4F6',
  gray200: '#E5E7EB',
  gray300: '#D1D5DB',
  gray400: '#9CA3AF',
  gray500: '#6B7280',
  gray600: '#4B5563',
  gray700: '#374151',
  gray800: '#1F2937',
  gray900: '#111827',
  
  // Backgrounds
  backgroundPrimary: '#FFFFFF',
  backgroundSecondary: '#F9FAFB',
  backgroundTertiary: '#F3F4F6',
  
  // Texte
  textPrimary: '#111827',
  textSecondary: '#6B7280',
  textTertiary: '#9CA3AF',
  textDisabled: '#D1D5DB',
  textOnPrimary: '#FFFFFF',
  
  // Bordures
  borderLight: '#F3F4F6',
  borderMedium: '#E5E7EB',
  borderDark: '#D1D5DB',
  
  // Matières (couleurs vibrantes)
  subjects: {
    math: '#4A90E2',
    french: '#EF4444',
    science: '#10B981',
    history: '#F59E0B',
    geography: '#06B6D4',
    english: '#7B68EE',
    physics: '#EC4899',
    chemistry: '#8B5CF6',
  },
  
  // Difficulté
  difficulty: {
    easy: '#10B981',
    medium: '#F59E0B',
    hard: '#EF4444',
  },
};

export const spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  xxl: 24,
  xxxl: 32,
  huge: 40,
};

export const radius = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  xxl: 24,
  round: 9999,
};

export const typography = {
  // Tailles de police
  size: {
    xs: 11,
    sm: 13,
    base: 15,
    lg: 17,
    xl: 20,
    xxl: 24,
    xxxl: 28,
    huge: 32,
  },
  
  // Poids
  weight: {
    light: '300',
    regular: '400',
    medium: '500',
    semibold: '600',
    bold: '700',
    extrabold: '800',
  },
  
  // Hauteur de ligne
  lineHeight: {
    tight: 1.2,
    normal: 1.5,
    relaxed: 1.75,
    loose: 2,
  },
};

// Shadows avec Platform.select pour compatibilité Android
export const shadows = {
  none: {},
  xs: Platform.select({
    ios: {
      shadowColor: colors.black,
      shadowOffset: { width: 0, height: 1 },
      shadowOpacity: 0.05,
      shadowRadius: 2,
    },
    android: {
      elevation: 1,
    },
    default: {
      elevation: 1,
    },
  }),
  sm: Platform.select({
    ios: {
      shadowColor: colors.black,
      shadowOffset: { width: 0, height: 2 },
      shadowOpacity: 0.08,
      shadowRadius: 4,
    },
    android: {
      elevation: 2,
    },
    default: {
      elevation: 2,
    },
  }),
  md: Platform.select({
    ios: {
      shadowColor: colors.black,
      shadowOffset: { width: 0, height: 4 },
      shadowOpacity: 0.1,
      shadowRadius: 8,
    },
    android: {
      elevation: 4,
    },
    default: {
      elevation: 4,
    },
  }),
  lg: Platform.select({
    ios: {
      shadowColor: colors.black,
      shadowOffset: { width: 0, height: 8 },
      shadowOpacity: 0.12,
      shadowRadius: 16,
    },
    android: {
      elevation: 6,
    },
    default: {
      elevation: 6,
    },
  }),
  xl: Platform.select({
    ios: {
      shadowColor: colors.black,
      shadowOffset: { width: 0, height: 12 },
      shadowOpacity: 0.15,
      shadowRadius: 24,
    },
    android: {
      elevation: 8,
    },
    default: {
      elevation: 8,
    },
  }),
};

// Animations (durées en ms)
export const animations = {
  fast: 150,
  normal: 250,
  slow: 350,
};

// Utilitaires
export const utils = {
  // Ajoute de la transparence à une couleur hex
  opacity: (color, opacity) => {
    const alpha = Math.round(opacity * 255).toString(16).padStart(2, '0');
    return `${color}${alpha}`;
  },
};

