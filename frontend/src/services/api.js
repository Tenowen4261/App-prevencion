// frontend/src/services/api.js
import axios from 'axios';

const api = axios.create({
  baseURL: process.env.VUE_APP_API_URL || 'http://localhost:8000',
});

// interceptor para añadir Authorization si existe token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth
export const login = async ({ correo, contraseña }) => {
  const resp = await api.post('/login', { correo, contraseña });
  // resp.data = { access_token, token_type, role }
  localStorage.setItem('access_token', resp.data.access_token);
  localStorage.setItem('role', resp.data.role);
  return resp.data;
};

export const logout = () => {
  localStorage.removeItem('access_token');
  localStorage.removeItem('role');
};

// pedir info del usuario actual (usa token)
export const getMe = async () => {
  const resp = await api.get('/users/me');
  return resp.data;
};

// Reportes
export const enviarReporte = async (formData) => {
  // formData debe ser FormData si incluye archivos
  const resp = await api.post('/reportes/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return resp.data;
};

export default api;
