/**
 * Auth Store — Zustand store for authentication state.
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { User, AuthTokens } from '@/core/types';
import apiClient, { setTokens, clearTokens, getTokens } from '@/core/api/client';

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (data: { email: string; password: string; first_name: string; last_name: string; organization_name: string }) => Promise<void>;
  logout: () => void;
  fetchProfile: () => Promise<void>;
  updateProfile: (data: Partial<User>) => Promise<void>;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      isAuthenticated: !!getTokens()?.access,
      isLoading: false,

      login: async (email, password) => {
        set({ isLoading: true });
        try {
          const { data } = await apiClient.post('/auth/login/', { email, password });
          const tokens: AuthTokens = data.data?.tokens || data.data;
          const user: User = data.data?.user || data.data;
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
          const tokens: AuthTokens = data.data?.tokens || data.data;
          const user: User = data.data?.user || data.data;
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
