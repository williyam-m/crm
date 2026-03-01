/**
 * Notification Store — real-time + fetched notifications.
 */
import { create } from 'zustand';
import apiClient from '@/core/api/client';

export const useNotificationStore = create((set) => ({
  notifications: [],
  unreadCount: 0,

  fetchNotifications: async () => {
    try {
      const { data } = await apiClient.get('/notifications/', { params: { page_size: 20 } });
      const list = data.data || [];
      set({
        notifications: list,
        unreadCount: list.filter((n) => !n.is_read).length,
      });
    } catch {
      // silent
    }
  },

  markAsRead: async (id) => {
    await apiClient.patch(`/notifications/${id}/`, { is_read: true });
    set((s) => ({
      notifications: s.notifications.map((n) => (n.id === id ? { ...n, is_read: true } : n)),
      unreadCount: Math.max(0, s.unreadCount - 1),
    }));
  },

  markAllRead: async () => {
    await apiClient.post('/notifications/mark-all-read/');
    set((s) => ({
      notifications: s.notifications.map((n) => ({ ...n, is_read: true })),
      unreadCount: 0,
    }));
  },

  addNotification: (n) => {
    set((s) => ({
      notifications: [n, ...s.notifications].slice(0, 50),
      unreadCount: s.unreadCount + 1,
    }));
  },
}));
