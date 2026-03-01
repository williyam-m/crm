/**
 * Auth Store — Zustand store for authentication state.
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import apiClient, { setTokens, clearTokens, getTokens } from '@/core/api/client';

export const useAuthStore = create(
  persist(
    (set) => ({
      user: null,
      isAuthenticated: !!getTokens()?.access,
      isLoading: false,

      login: async (email, password) => {
        set({ isLoading: true });
        try {
          const { data } = await apiClient.post('/auth/login/', { email, password });
          const tokens = data.data?.tokens || data.data;
          const user = data.data?.user || data.data;
          setTokens(tokens.access, tokens.refresh);
          set({ user, isAuthenticated: true, isLoading: false });
        } catch (error) {
          set({ isLoading: false });
          throw error;
        }
      },

      register: async (payload) => {
        set({ isLoading: true });
        try {
          const { data } = await apiClient.post('/auth/register/', payload);
          const tokens = data.data?.tokens || data.data;
          const user = data.data?.user || data.data;
          setTokens(tokens.access, tokens.refresh);
          set({ user, isAuthenticated: true, isLoading: false });
        } catch (error) {
          set({ isLoading: false });
          throw error;
        }
      },

      logout: () => {
        clearTokens();
        set({ user: null, isAuthenticated: false });
      },

      fetchProfile: async () => {
        try {
          const { data } = await apiClient.get('/auth/profile/');
          set({ user: data.data, isAuthenticated: true });
        } catch {
          clearTokens();
          set({ user: null, isAuthenticated: false });
        }
      },

      updateProfile: async (updates) => {
        const { data } = await apiClient.patch('/auth/profile/', updates);
        set({ user: data.data });
      },
    }),
    {
      name: 'crm-auth',
      partialize: (state) => ({ user: state.user, isAuthenticated: state.isAuthenticated }),
    },
  ),
);
