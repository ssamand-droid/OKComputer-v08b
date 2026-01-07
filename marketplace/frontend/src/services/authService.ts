import axios from 'axios';
import { LoginResponse, RegisterResponse, RefreshTokenResponse, User } from '../types/auth';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        const refreshToken = localStorage.getItem('refreshToken');
        if (refreshToken) {
          const response = await authService.refreshToken(refreshToken);
          localStorage.setItem('authToken', response.access);
          
          // Retry the original request
          originalRequest.headers.Authorization = `Bearer ${response.access}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        // Refresh failed, logout
        localStorage.removeItem('authToken');
        localStorage.removeItem('refreshToken');
        localStorage.removeItem('authUser');
        window.location.href = '/login';
      }
    }
    
    return Promise.reject(error);
  }
);

export const authService = {
  // Authentication
  async login(email: string, password: string): Promise<LoginResponse> {
    const response = await api.post('/auth/login/', { email, password });
    if (response.data.refresh) {
      localStorage.setItem('refreshToken', response.data.refresh);
    }
    return response.data;
  },

  async register(userData: {
    email: string;
    username: string;
    password: string;
    password_confirm: string;
    first_name: string;
    last_name: string;
    phone_number?: string;
    user_type: 'customer' | 'technician';
  }): Promise<RegisterResponse> {
    const response = await api.post('/auth/register/', userData);
    if (response.data.refresh) {
      localStorage.setItem('refreshToken', response.data.refresh);
    }
    return response.data;
  },

  async logout(): Promise<void> {
    const refreshToken = localStorage.getItem('refreshToken');
    if (refreshToken) {
      try {
        await api.post('/auth/logout/', { refresh_token: refreshToken });
      } catch (error) {
        console.error('Logout error:', error);
      }
    }
    
    localStorage.removeItem('authToken');
    localStorage.removeItem('refreshToken');
    localStorage.removeItem('authUser');
  },

  async refreshToken(refreshToken: string): Promise<RefreshTokenResponse> {
    const response = await api.post('/auth/refresh/', { refresh: refreshToken });
    return response.data;
  },

  async getCurrentUser(token?: string): Promise<User> {
    const headers = token ? { Authorization: `Bearer ${token}` } : {};
    const response = await api.get('/auth/me/', { headers });
    return response.data;
  },

  // Password management
  async changePassword(oldPassword: string, newPassword: string): Promise<void> {
    await api.post('/auth/password/change/', {
      old_password: oldPassword,
      new_password: newPassword,
      new_password_confirm: newPassword,
    });
  },

  async requestPasswordReset(email: string): Promise<void> {
    await api.post('/auth/password/reset/', { email });
  },

  async resetPassword(uid: string, token: string, newPassword: string): Promise<void> {
    await api.post(`/auth/password/reset/confirm/${uid}/${token}/`, {
      new_password: newPassword,
      new_password_confirm: newPassword,
    });
  },

  // Profile management
  async updateProfile(profileData: Partial<User>): Promise<User> {
    const response = await api.patch('/auth/profile/', profileData);
    return response.data;
  },

  async uploadAvatar(file: File): Promise<{ avatar: string }> {
    const formData = new FormData();
    formData.append('avatar', file);
    
    const response = await api.post('/auth/avatar/upload/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },

  // Verification
  async requestVerification(): Promise<void> {
    await api.post('/verification/request/');
  },

  async getVerificationStatus(): Promise<{
    status: 'pending' | 'approved' | 'rejected';
    documents: any[];
  }> {
    const response = await api.get('/verification/status/');
    return response.data;
  },

  async uploadVerificationDocument(
    documentType: string,
    file: File,
    description?: string
  ): Promise<void> {
    const formData = new FormData();
    formData.append('document_type', documentType);
    formData.append('file', file);
    if (description) {
      formData.append('description', description);
    }
    
    await api.post('/verification/documents/upload/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  // Skills
  async getSkills(): Promise<any[]> {
    const response = await api.get('/technician/skills/');
    return response.data;
  },

  async addSkill(skillId: string, proficiency: number, yearsExperience: number, certified: boolean): Promise<void> {
    await api.post('/technician/skills/add/', {
      skill_id: skillId,
      proficiency_level: proficiency,
      years_experience: yearsExperience,
      certified,
    });
  },

  // Health check
  async healthCheck(): Promise<{ status: string }> {
    const response = await api.get('/auth/health/');
    return response.data;
  },
};

export default api;