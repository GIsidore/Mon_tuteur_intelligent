import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
  Alert,
  ScrollView,
  TouchableOpacity,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { colors, spacing } from '../theme/colors';
import CustomButton from '../components/CustomButton';
import { useAuthStore } from '../store/authStore';

const LEVEL_OPTIONS = [
  'CP1', 'CP2', 'CE1', 'CE2', 'CM1', 'CM2',
  '6e', '5e', '4e', '3e',
  '2nde', '1ere', 'Tle'
];

export default function LoginScreen() {
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [passwordConfirm, setPasswordConfirm] = useState('');
  const [level, setLevel] = useState('CE2');
  const [showLevelPicker, setShowLevelPicker] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  
  const { login, register, loading } = useAuthStore();

  const handleSubmit = async () => {
    // Validation
    if (!username.trim() || !password.trim()) {
      Alert.alert('Erreur', 'Veuillez remplir tous les champs obligatoires');
      return;
    }

    if (isLogin) {
      // Mode connexion
      const result = await login(username.trim(), password);
      if (!result.success) {
        Alert.alert('Erreur de connexion', result.error);
      }
    } else {
      // Mode inscription
      if (!email.trim()) {
        Alert.alert('Erreur', 'L\'email est obligatoire pour l\'inscription');
        return;
      }
      
      if (password !== passwordConfirm) {
        Alert.alert('Erreur', 'Les mots de passe ne correspondent pas');
        return;
      }

      if (password.length < 8) {
        Alert.alert('Erreur', 'Le mot de passe doit contenir au moins 8 caractères');
        return;
      }
      
      const result = await register({
        username: username.trim(),
        email: email.trim().toLowerCase(),
        password,
        password_confirm: passwordConfirm,
        level,
      });
      
      if (!result.success) {
        Alert.alert('Erreur d\'inscription', result.error);
      }
    }
  };

  const switchMode = () => {
    setIsLogin(!isLogin);
    setPasswordConfirm('');
    setEmail('');
  };

  const fillTestCredentials = () => {
    setUsername('eleve_test');
    setPassword('password123');
    setIsLogin(true);
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView 
        contentContainerStyle={styles.scrollContent}
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
      >
        {/* Header avec logo */}
        <View style={styles.header}>
          <View style={styles.logoContainer}>
            <Text style={styles.emoji}>📚</Text>
          </View>
          <Text style={styles.title}>Tuteur Intelligent</Text>
          <Text style={styles.subtitle}>
            {isLogin ? 'Content de te revoir !' : 'Commence ton apprentissage'}
          </Text>
        </View>

        {/* Formulaire */}
        <View style={styles.form}>
          {/* Username */}
          <View style={styles.inputGroup}>
            <Text style={styles.label}>Nom d'utilisateur *</Text>
            <View style={styles.inputContainer}>
              <Ionicons name="person-outline" size={20} color={colors.textSecondary} style={styles.inputIcon} />
              <TextInput
                style={styles.input}
                placeholder="Ton pseudo"
                value={username}
                onChangeText={setUsername}
                autoCapitalize="none"
                autoCorrect={false}
                editable={!loading}
              />
            </View>
          </View>

          {/* Email (inscription uniquement) */}
          {!isLogin && (
            <View style={styles.inputGroup}>
              <Text style={styles.label}>Email *</Text>
              <View style={styles.inputContainer}>
                <Ionicons name="mail-outline" size={20} color={colors.textSecondary} style={styles.inputIcon} />
                <TextInput
                  style={styles.input}
                  placeholder="ton@email.com"
                  value={email}
                  onChangeText={setEmail}
                  keyboardType="email-address"
                  autoCapitalize="none"
                  autoCorrect={false}
                  editable={!loading}
                />
              </View>
            </View>
          )}

          {/* Password */}
          <View style={styles.inputGroup}>
            <Text style={styles.label}>Mot de passe *</Text>
            <View style={styles.inputContainer}>
              <Ionicons name="lock-closed-outline" size={20} color={colors.textSecondary} style={styles.inputIcon} />
              <TextInput
                style={styles.input}
                placeholder="••••••••"
                value={password}
                onChangeText={setPassword}
                secureTextEntry={!showPassword}
                editable={!loading}
              />
              <TouchableOpacity 
                onPress={() => setShowPassword(!showPassword)}
                style={styles.eyeIcon}
              >
                <Ionicons 
                  name={showPassword ? "eye-outline" : "eye-off-outline"} 
                  size={20} 
                  color={colors.textSecondary} 
                />
              </TouchableOpacity>
            </View>
          </View>

          {/* Password confirm (inscription uniquement) */}
          {!isLogin && (
            <View style={styles.inputGroup}>
              <Text style={styles.label}>Confirmer le mot de passe *</Text>
              <View style={styles.inputContainer}>
                <Ionicons name="lock-closed-outline" size={20} color={colors.textSecondary} style={styles.inputIcon} />
                <TextInput
                  style={styles.input}
                  placeholder="••••••••"
                  value={passwordConfirm}
                  onChangeText={setPasswordConfirm}
                  secureTextEntry={!showPassword}
                  editable={!loading}
                />
              </View>
            </View>
          )}

          {/* Level (inscription uniquement) */}
          {!isLogin && (
            <View style={styles.inputGroup}>
              <Text style={styles.label}>Niveau scolaire *</Text>
              <TouchableOpacity
                style={styles.inputContainer}
                onPress={() => setShowLevelPicker(!showLevelPicker)}
                disabled={loading}
              >
                <Ionicons name="school-outline" size={20} color={colors.textSecondary} style={styles.inputIcon} />
                <Text style={styles.inputText}>{level}</Text>
                <Ionicons name="chevron-down" size={20} color={colors.textSecondary} style={styles.chevronIcon} />
              </TouchableOpacity>
              
              {/* Level picker */}
              {showLevelPicker && (
                <View style={styles.levelPicker}>
                  <ScrollView style={styles.levelPickerScroll}>
                    {LEVEL_OPTIONS.map((lvl) => (
                      <TouchableOpacity
                        key={lvl}
                        style={[
                          styles.levelOption,
                          level === lvl && styles.levelOptionSelected
                        ]}
                        onPress={() => {
                          setLevel(lvl);
                          setShowLevelPicker(false);
                        }}
                      >
                        <Text style={[
                          styles.levelOptionText,
                          level === lvl && styles.levelOptionTextSelected
                        ]}>
                          {lvl}
                        </Text>
                        {level === lvl && (
                          <Ionicons name="checkmark" size={20} color={colors.primary} />
                        )}
                      </TouchableOpacity>
                    ))}
                  </ScrollView>
                </View>
              )}
            </View>
          )}

          {/* Submit button */}
          <CustomButton
            title={isLogin ? 'Se connecter' : 'S\'inscrire'}
            onPress={handleSubmit}
            loading={loading}
            style={styles.submitButton}
          />

          {/* Switch mode */}
          <TouchableOpacity
            onPress={switchMode}
            disabled={loading}
          >
            <Text style={styles.switchText}>
              {isLogin 
                ? 'Pas de compte ? Inscris-toi' 
                : 'Déjà un compte ? Connecte-toi'}
            </Text>
          </TouchableOpacity>

          {/* Test credentials (dev only) */}
          {__DEV__ && (
            <CustomButton
              title="🧪 Connexion test rapide"
              onPress={fillTestCredentials}
              variant="secondary"
              style={styles.testButton}
            />
          )}
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.backgroundLight,
  },
  scrollContent: {
    flexGrow: 1,
    justifyContent: 'center',
    padding: spacing.lg,
    paddingTop: spacing.xxl,
  },
  header: {
    alignItems: 'center',
    marginBottom: 40,
  },
  logoContainer: {
    width: 80,
    height: 80,
    backgroundColor: colors.primary,
    borderRadius: 20,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: spacing.md,
  },
  emoji: {
    fontSize: 48,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: colors.primary,
    marginBottom: spacing.sm,
  },
  subtitle: {
    fontSize: 16,
    color: colors.textSecondary,
    textAlign: 'center',
  },
  form: {
    gap: spacing.md,
  },
  inputGroup: {
    gap: spacing.sm,
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: colors.textPrimary,
  },
  inputContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: colors.backgroundWhite,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 12,
    paddingHorizontal: spacing.md,
    height: 52,
  },
  inputIcon: {
    marginRight: spacing.sm,
  },
  input: {
    flex: 1,
    fontSize: 16,
    color: colors.textPrimary,
  },
  inputText: {
    flex: 1,
    fontSize: 16,
    color: colors.textPrimary,
  },
  eyeIcon: {
    padding: spacing.sm,
  },
  chevronIcon: {
    marginLeft: spacing.sm,
  },
  levelPicker: {
    marginTop: spacing.sm,
    backgroundColor: colors.backgroundWhite,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: colors.border,
    maxHeight: 250,
  },
  levelPickerScroll: {
    maxHeight: 250,
  },
  levelOption: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: colors.grayLight,
  },
  levelOptionSelected: {
    backgroundColor: colors.primaryLight + '20',
  },
  levelOptionText: {
    fontSize: 16,
    color: colors.textPrimary,
  },
  levelOptionTextSelected: {
    fontWeight: '600',
    color: colors.primary,
  },
  submitButton: {
    marginTop: spacing.sm,
  },
  switchText: {
    textAlign: 'center',
    color: colors.primary,
    fontSize: 14,
    fontWeight: '600',
    marginTop: spacing.sm,
  },
  testButton: {
    marginTop: spacing.md,
  },
});
