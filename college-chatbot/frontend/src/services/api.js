import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (email, password) => api.post('/auth/login', { email, password }),
  getCurrentUser: () => api.get('/auth/me'),
  getProfile: () => api.get('/auth/profile'),
  updateProfile: (data) => api.put('/auth/profile', data),
  getAttendanceStats: () => api.get('/auth/attendance-stats'),
  register: (data) => api.post('/auth/register', data),
};

// Chat API
export const chatAPI = {
  sendMessage: (data) => api.post('/chat/message', data),
  getSuggestions: () => api.get('/chat/suggestions'),
  getPortals: () => api.get('/chat/portals'),
  getFAQ: (category) => api.get(`/chat/faq${category ? `?category=${category}` : ''}`),
  submitFeedback: (messageId, rating, feedback) => 
    api.post('/chat/feedback', { message_id: messageId, rating, feedback }),
  getAnalytics: () => api.get('/chat/analytics'),
  
  // Language and Voice API
  getLanguages: () => api.get('/chat/languages'),
  getVoiceStatus: () => api.get('/chat/voice/status'),
  speechToText: (audioData, language = 'en') => 
    api.post('/chat/voice/speech-to-text', audioData, {
      headers: { 'Content-Type': 'application/octet-stream' },
      params: { language }
    }),
  textToSpeech: (text, language = 'en') => 
    api.post('/chat/voice/text-to-speech', null, {
      params: { text, language }
    }),
  detectLanguage: (text) => api.post('/chat/detect-language', { text }),
  translate: (text, targetLanguage, sourceLanguage) => 
    api.post('/chat/translate', { text, target_language: targetLanguage, source_language: sourceLanguage }),
};

// ERP API
export const erpAPI = {
  getAttendance: () => api.get('/erp/attendance'),
  getResults: (semester) => api.get(`/erp/results${semester ? `?semester=${semester}` : ''}`),
  getFees: () => api.get('/erp/fees'),
  getSchedule: () => api.get('/erp/schedule'),
  getNotifications: (limit) => api.get(`/erp/notifications${limit ? `?limit=${limit}` : ''}`),
  markNotificationRead: (notificationId) => api.post(`/erp/notifications/${notificationId}/read`),
  getDetailedProfile: () => api.get('/erp/profile'),
};

// Admin API
export const adminAPI = {
  getDashboard: () => api.get('/admin/dashboard'),
  getDetailedAnalytics: (data) => api.post('/admin/analytics/detailed', data),
  getFAQ: () => api.get('/admin/faq'),
  addFAQ: (data) => api.post('/admin/faq', data),
  updateFAQ: (id, data) => api.put(`/admin/faq/${id}`, data),
  deleteFAQ: (id) => api.delete(`/admin/faq/${id}`),
  getPortals: () => api.get('/admin/portals'),
  addPortal: (data) => api.post('/admin/portals', data),
  getFeedback: (limit) => api.get(`/admin/feedback${limit ? `?limit=${limit}` : ''}`),
  getSystemHealth: () => api.get('/admin/system/health'),
  getStudentAnalytics: () => api.get('/auth/admin/student-analytics'),
};

export default api;
