import axios from 'axios';

// API URL from environment or default - production ready
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 300000, // 5 minute timeout for LLM processing
});

// Request interceptor for authentication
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
    // Handle common errors
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Retry logic with exponential backoff
const retryRequest = async (fn, retries = 3, delay = 1000) => {
  for (let i = 0; i < retries; i++) {
    try {
      return await fn();
    } catch (error) {
      if (i === retries - 1) throw error;
      if (error.response?.status >= 500) {
        await new Promise(r => setTimeout(r, delay * Math.pow(2, i)));
      } else {
        throw error;
      }
    }
  }
};

// Auth endpoints
export const login = async (email, password) => {
  const params = new URLSearchParams();
  params.append('username', email);
  params.append('password', password);
  const response = await api.post('/auth/login', params, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded'
    }
  });
  return response.data;
};

export const signup = async (email, password, fullName) => {
  const response = await api.post('/auth/signup', null, {
    params: { email, password, full_name: fullName }
  });
  return response.data;
};

// Integration endpoints
export const getIntegrations = async () => {
  try {
    const response = await api.get('/integrations');
    return response.data;
  } catch {
    // Fallback mock data if endpoint not implemented
    return [
      { id: 'zoom', name: 'Zoom', connected: false, icon: 'video' },
      { id: 'google_meet', name: 'Google Meet', connected: false, icon: 'calendar' },
      { id: 'teams', name: 'Microsoft Teams', connected: false, icon: 'users' }
    ];
  }
};

export const getAuthUrl = async (platform) => {
  const response = await api.get(`/integrations/${platform}/authorize`);
  return response.data.url;
};

// Meeting endpoints
export const uploadAndAnalyze = async (file, email = null, scenario = 'meeting', onProgress = null) => {
  const formData = new FormData();
  formData.append('file', file);
  // Email is not currently used by backend /documents/upload but we keep it in case we add it to metadata later
  if (email) {
    formData.append('email', email);
  }
  // Scenario is mandatory for new backend
  formData.append('scenario', scenario || 'meeting');

  const config = {
    headers: { 'Content-Type': 'multipart/form-data' },
  };

  if (onProgress) {
    config.onUploadProgress = (progressEvent) => {
      const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
      onProgress(percentCompleted);
    };
  }

  const response = await api.post('/documents/upload', formData, config);
  return response.data;
};

export const getMeeting = async (meetingId, token = null) => {
  return retryRequest(async () => {
    const config = {};
    if (token) {
      config.params = { token };
    }
    // Try new documents endpoint first, fallback to old meetings
    try {
      const response = await api.get(`/documents/${meetingId}`, config);
      return response.data;
    } catch (err) {
      if (err.response?.status === 404) {
        // Fallback to old meetings endpoint for legacy data
        const response = await api.get(`/meetings/${meetingId}`, config);
        return response.data;
      }
      throw err;
    }
  });
};

export const getMeetings = async (limit = 50, offset = 0) => {
  const response = await api.get('/meetings/', { params: { limit, offset } });
  return response.data;
};

export const deleteMeeting = async (meetingId) => {
  await api.delete(`/meetings/${meetingId}`);
};

export const shareMeeting = async (meetingId, days = 7) => {
  const response = await api.post(`/meetings/${meetingId}/share`, {
    expires_in_days: days
  });
  return response.data;
};

// Health check
export const healthCheck = async () => {
  const response = await api.get('/health');
  return response.data;
};

export default api;
