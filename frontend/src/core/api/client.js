/**
 * Axios API Client — centralized HTTP layer with JWT, refresh, tenant headers.
 */
import axios from 'axios';
import { APP_CONFIG } from '@/core/config';

const apiClient = axios.create({
  baseURL: APP_CONFIG.API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
});

// ---- Token helpers ----
export function getTokens() {
  try {
    const raw = localStorage.getItem(APP_CONFIG.TOKEN_STORAGE_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function setTokens(access, refresh) {
  localStorage.setItem(APP_CONFIG.TOKEN_STORAGE_KEY, JSON.stringify({ access, refresh }));
}

export function clearTokens() {
  localStorage.removeItem(APP_CONFIG.TOKEN_STORAGE_KEY);
}

// ---- Request interceptor ----
apiClient.interceptors.request.use((config) => {
  const tokens = getTokens();
  if (tokens?.access) {
    config.headers.Authorization = `Bearer ${tokens.access}`;
  }
  return config;
});

// ---- Response interceptor (auto-refresh) ----
let isRefreshing = false;
let failedQueue = [];

function processQueue(error, token = null) {
  failedQueue.forEach(({ resolve, reject }) => {
    if (error) reject(error);
    else resolve(token);
  });
  failedQueue = [];
}

apiClient.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        }).then((token) => {
          original.headers.Authorization = `Bearer ${token}`;
          return apiClient(original);
        });
      }
      original._retry = true;
      isRefreshing = true;
      const tokens = getTokens();
      if (!tokens?.refresh) {
        clearTokens();
        window.location.href = '/login';
        return Promise.reject(error);
      }
      try {
        const { data } = await axios.post(`${APP_CONFIG.API_BASE_URL}/auth/token/refresh/`, {
          refresh: tokens.refresh,
        });
        const newAccess = data.data?.access || data.access;
        setTokens(newAccess, tokens.refresh);
        processQueue(null, newAccess);
        original.headers.Authorization = `Bearer ${newAccess}`;
        return apiClient(original);
      } catch (refreshError) {
        processQueue(refreshError, null);
        clearTokens();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }
    return Promise.reject(error);
  },
);

export default apiClient;
