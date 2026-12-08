import { authService } from './authService';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const getHeaders = () => ({
  'Content-Type': 'application/json',
  Authorization: `Bearer ${authService.getToken()}`,
});

export const profileService = {
  async getProfile() {
    const response = await fetch(`${API_BASE}/profile`, {
      method: 'GET',
      headers: getHeaders(),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Failed to load profile');
    return data;
  },

  async updateProfile(profilePayload) {
    const response = await fetch(`${API_BASE}/profile`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(profilePayload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Failed to update profile');
    return data;
  },

  async getDashboard() {
    const response = await fetch(`${API_BASE}/dashboard`, {
      method: 'GET',
      headers: getHeaders(),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Failed to load dashboard');
    return data;
  },
};