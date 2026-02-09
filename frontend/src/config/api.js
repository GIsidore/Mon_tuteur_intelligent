import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

const API_BASE_URL = 'http://192.168.11.105:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ==========================================
// INTERCEPTEUR REQUEST - Ajouter token JWT
// ==========================================
api.interceptors.request.use(
  async (config) => {
    try {
      const token = await AsyncStorage.getItem('access_token');
      console.log('🔑 Token récupéré:', token ? 'OUI ✅' : 'NON ❌');
      
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
        console.log('📤 Authorization header ajouté');
      } else {
        console.warn('⚠️ Pas de token trouvé');
      }
    } catch (error) {
      console.error('❌ Erreur récupération token:', error);
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// ==========================================
// INTERCEPTEUR RESPONSE - Auto-refresh token
// ==========================================
api.interceptors.response.use(
  (response) => {
    console.log('✅ Réponse API:', response.config.url, response.status);
    return response;
  },
  async (error) => {
    console.error('❌ Erreur API:', error.config?.url, error.response?.status);
    
    const originalRequest = error.config;

    // Si erreur 401 et pas déjà tenté de refresh
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = await AsyncStorage.getItem('refresh_token');
        
        if (!refreshToken) {
          throw new Error('Pas de refresh token');
        }

        console.log('🔄 Tentative de refresh du token...');
        
        // Appeler l'endpoint de refresh
        const response = await axios.post(
          `${API_BASE_URL}/auth/token/refresh/`,
          { refresh: refreshToken }
        );

        const { access } = response.data;
        
        // Sauvegarder le nouveau token
        await AsyncStorage.setItem('access_token', access);
        console.log('✅ Token refreshed avec succès');

        // Réessayer la requête originale avec le nouveau token
        originalRequest.headers.Authorization = `Bearer ${access}`;
        return api(originalRequest);
        
      } catch (refreshError) {
        // Si le refresh échoue, déconnecter l'utilisateur
        console.error('❌ Refresh token échoué:', refreshError);
        await AsyncStorage.multiRemove(['access_token', 'refresh_token', 'user']);
        
        // Recharger la page pour retourner au login
        if (typeof window !== 'undefined') {
          window.location.reload();
        }
        
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export default api;
export { API_BASE_URL };
