import React from 'react';
import { TouchableOpacity, Text, StyleSheet, ActivityIndicator, View } from 'react-native';
import { colors, spacing, radius, typography, shadows } from '../theme/colors';

export default function CustomButton({ 
  title, 
  onPress, 
  variant = 'primary',
  size = 'large',
  loading = false,
  disabled = false,
  style,
  icon,
  iconPosition = 'left',
  fullWidth = true,
}) {
  const getButtonStyle = () => {
    const baseStyle = [styles.button];
    
    // Variant
    if (variant === 'primary') baseStyle.push(styles.buttonPrimary);
    else if (variant === 'secondary') baseStyle.push(styles.buttonSecondary);
    else if (variant === 'outline') baseStyle.push(styles.buttonOutline);
    else if (variant === 'ghost') baseStyle.push(styles.buttonGhost);
    else if (variant === 'success') baseStyle.push(styles.buttonSuccess);
    else if (variant === 'warning') baseStyle.push(styles.buttonWarning);
    else if (variant === 'danger') baseStyle.push(styles.buttonDanger);
    
    // Size
    if (size === 'small') baseStyle.push(styles.buttonSmall);
    else if (size === 'large') baseStyle.push(styles.buttonLarge);
    
    // States
    if (disabled) baseStyle.push(styles.buttonDisabled);
    if (!fullWidth) baseStyle.push(styles.buttonNotFull);
    
    return [...baseStyle, style];
  };

  const getTextStyle = () => {
    const baseStyle = [styles.text];
    
    if (variant === 'primary') baseStyle.push(styles.textPrimary);
    else if (variant === 'secondary') baseStyle.push(styles.textSecondary);
    else if (variant === 'outline') baseStyle.push(styles.textOutline);
    else if (variant === 'ghost') baseStyle.push(styles.textGhost);
    else if (variant === 'success') baseStyle.push(styles.textSuccess);
    else if (variant === 'warning') baseStyle.push(styles.textWarning);
    else if (variant === 'danger') baseStyle.push(styles.textDanger);
    
    if (size === 'small') baseStyle.push(styles.textSmall);
    else if (size === 'large') baseStyle.push(styles.textLarge);
    
    return baseStyle;
  };

  const renderContent = () => {
    if (loading) {
      return (
        <ActivityIndicator 
          color={variant === 'primary' || variant === 'success' || variant === 'warning' || variant === 'danger' 
            ? colors.white 
            : colors.primary
          } 
        />
      );
    }

    return (
      <View style={styles.content}>
        {icon && iconPosition === 'left' && icon}
        <Text style={getTextStyle()}>{title}</Text>
        {icon && iconPosition === 'right' && icon}
      </View>
    );
  };

  return (
    <TouchableOpacity
      style={getButtonStyle()}
      onPress={onPress}
      disabled={disabled || loading}
      activeOpacity={0.7}
    >
      {renderContent()}
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  button: {
    paddingVertical: spacing.lg,
    paddingHorizontal: spacing.xl,
    borderRadius: radius.lg,
    alignItems: 'center',
    justifyContent: 'center',
    minHeight: 54,
  },
  buttonPrimary: {
    backgroundColor: colors.primary,
    ...shadows.sm,
  },
  buttonSecondary: {
    backgroundColor: colors.secondary,
    ...shadows.sm,
  },
  buttonOutline: {
    backgroundColor: 'transparent',
    borderWidth: 2,
    borderColor: colors.primary,
  },
  buttonGhost: {
    backgroundColor: 'transparent',
  },
  buttonSuccess: {
    backgroundColor: colors.success,
    ...shadows.sm,
  },
  buttonWarning: {
    backgroundColor: colors.warning,
    ...shadows.sm,
  },
  buttonDanger: {
    backgroundColor: colors.error,
    ...shadows.sm,
  },
  buttonSmall: {
    paddingVertical: spacing.md,
    paddingHorizontal: spacing.lg,
    minHeight: 42,
  },
  buttonLarge: {
    paddingVertical: spacing.lg,
    paddingHorizontal: spacing.xl,
    minHeight: 54,
  },
  buttonDisabled: {
    opacity: 0.5,
  },
  buttonNotFull: {
    alignSelf: 'flex-start',
  },
  content: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.sm,
  },
  text: {
    fontSize: typography.size.base,
    fontWeight: typography.weight.semibold,
  },
  textPrimary: {
    color: colors.white,
  },
  textSecondary: {
    color: colors.white,
  },
  textOutline: {
    color: colors.primary,
  },
  textGhost: {
    color: colors.primary,
  },
  textSuccess: {
    color: colors.white,
  },
  textWarning: {
    color: colors.white,
  },
  textDanger: {
    color: colors.white,
  },
  textSmall: {
    fontSize: typography.size.sm,
  },
  textLarge: {
    fontSize: typography.size.base,
  },
});

