import { create } from 'zustand';
import AsyncStorage from '@react-native-async-storage/async-storage';
import api from '../config/api';

export const useAuthStore = create((set, get) => ({
  // État
  user: null,
  isAuthenticated: false,
  loading: false,
  error: null,

  // ==========================================
  // Charger le token au démarrage de l'app
  // ==========================================
  loadToken: async () => {
    try {
      const token = await AsyncStorage.getItem('access_token');
      const userStr = await AsyncStorage.getItem('user');
      
      if (token && userStr) {
        const user = JSON.parse(userStr);
        set({ isAuthenticated: true, user });
        console.log('✅ Token chargé, utilisateur connecté:', user.username);
      } else {
        console.log('ℹ️ Aucun token trouvé');
      }
    } catch (error) {
      console.error('❌ Erreur chargement token:', error);
      set({ error: error.message });
    }
  },

  // ==========================================
  // Connexion
  // ==========================================
  login: async (username, password) => {
    set({ loading: true, error: null });
    
    try {
      console.log('🔄 Tentative de connexion:', username);
      
      const response = await api.post('/auth/login/', { 
        username, 
        password 
      });
      
      const { user, tokens } = response.data;

      // Sauvegarder les tokens et les données utilisateur
      await AsyncStorage.setItem('access_token', tokens.access);
      await AsyncStorage.setItem('refresh_token', tokens.refresh);
      await AsyncStorage.setItem('user', JSON.stringify(user));

      set({ user, isAuthenticated: true, loading: false });
      console.log('✅ Connexion réussie:', user.username);
      
      return { success: true };
      
    } catch (error) {
      console.error('❌ Erreur de connexion:', error);
      
      set({ loading: false });
      
      const errorMessage = error.response?.data?.error || 
                          error.response?.data?.detail || 
                          error.message ||
                          'Erreur de connexion';
      
      set({ error: errorMessage });
      return { success: false, error: errorMessage };
    }
  },

  // ==========================================
  // Inscription
  // ==========================================
  register: async (userData) => {
    set({ loading: true, error: null });
    
    try {
      console.log('🔄 Tentative d\'inscription:', userData.username);
      
      const response = await api.post('/auth/register/', userData);
      const { user, tokens } = response.data;

      // Sauvegarder les tokens et les données utilisateur
      await AsyncStorage.setItem('access_token', tokens.access);
      await AsyncStorage.setItem('refresh_token', tokens.refresh);
      await AsyncStorage.setItem('user', JSON.stringify(user));

      set({ user, isAuthenticated: true, loading: false });
      console.log('✅ Inscription réussie:', user.username);
      
      return { success: true };
      
    } catch (error) {
      console.error('❌ Erreur d\'inscription:', error);
      
      set({ loading: false });
      
      const errorData = error.response?.data;
      let errorMessage = 'Erreur lors de l\'inscription';
      
      if (errorData) {
        // Formater les erreurs de validation Django
        if (typeof errorData === 'object' && !errorData.detail) {
          errorMessage = Object.entries(errorData)
            .map(([key, value]) => {
              const valueStr = Array.isArray(value) ? value.join(', ') : value;
              return `${key}: ${valueStr}`;
            })
            .join('\n');
        } else {
          errorMessage = errorData.detail || errorData.error || errorMessage;
        }
      }
      
      set({ error: errorMessage });
      return { success: false, error: errorMessage };
    }
  },

  // ==========================================
  // Déconnexion
  // ==========================================
  logout: async () => {
    try {
      const refreshToken = await AsyncStorage.getItem('refresh_token');
      
      // Appeler l'API pour blacklister le token
      if (refreshToken) {
        try {
          await api.post('/auth/logout/', { refresh: refreshToken });
          console.log('✅ Token blacklisté sur le serveur');
        } catch (error) {
          console.error('⚠️ Erreur blacklist token:', error);
        }
      }
    } catch (error) {
      console.error('❌ Erreur lors de la déconnexion:', error);
    } finally {
      // Nettoyer le stockage local
      await AsyncStorage.multiRemove(['access_token', 'refresh_token', 'user']);
      set({ user: null, isAuthenticated: false, error: null });
      console.log('✅ Déconnexion locale réussie');
    }
  },

  // ==========================================
  // Mettre à jour les données utilisateur
  // ==========================================
  updateUser: async (userData) => {
    const currentUser = get().user;
    const updatedUser = { ...currentUser, ...userData };
    
    await AsyncStorage.setItem('user', JSON.stringify(updatedUser));
    set({ user: updatedUser });
  },

  // ==========================================
  // Nettoyer les erreurs
  // ==========================================
  clearError: () => {
    set({ error: null });
  },
}));
