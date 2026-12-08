const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const authService = {
  async register(userData) {
    const response = await fetch(`${API_BASE}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(userData),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Registration failed');
    return data;
  },

  async login(credentials) {
    const response = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(credentials),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Invalid credentials');
    if (data.access_token) {
      localStorage.setItem('borrowwise_token', data.access_token);
    }
    return data;
  },

  logout() {
    localStorage.removeItem('borrowwise_token');
  },

  getToken() {
    return localStorage.getItem('borrowwise_token');
  },
};