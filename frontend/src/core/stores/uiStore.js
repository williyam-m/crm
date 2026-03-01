/**
 * UI Store — sidebar state, theme, modals.
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { APP_CONFIG } from '@/core/config';

export const useUIStore = create(
  persist(
    (set) => ({
      sidebarCollapsed: false,
      toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),
      setSidebarCollapsed: (v) => set({ sidebarCollapsed: v }),
      commandPaletteOpen: false,
      setCommandPaletteOpen: (v) => set({ commandPaletteOpen: v }),
    }),
    {
      name: APP_CONFIG.SIDEBAR_STORAGE_KEY,
      partialize: (s) => ({ sidebarCollapsed: s.sidebarCollapsed }),
    },
  ),
);
