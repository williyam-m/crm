/**
 * App — root component with route definitions.
 */
import { Suspense, lazy, useEffect } from 'react';
import { Routes, Route } from 'react-router-dom';
import { AppLayout, AuthLayout } from '@/layouts';
import { PrivateRoute } from '@/routes/PrivateRoute';
import { PageSkeleton } from '@/shared/components';
import { useAuthStore, useNotificationStore } from '@/core/stores';
import { useWebSocket } from '@/shared/hooks';
import type { Notification } from '@/core/types';

// Lazy-loaded pages for code splitting
const LoginPage = lazy(() => import('@/pages/auth/LoginPage'));
const RegisterPage = lazy(() => import('@/pages/auth/RegisterPage'));
const DashboardPage = lazy(() => import('@/pages/dashboard/DashboardPage'));
const LeadsPage = lazy(() => import('@/pages/leads/LeadsPage'));
const LeadDetailPage = lazy(() => import('@/pages/leads/LeadDetailPage'));
const ContactsPage = lazy(() => import('@/pages/contacts/ContactsPage'));
const AccountsPage = lazy(() => import('@/pages/accounts/AccountsPage'));
const DealsPage = lazy(() => import('@/pages/deals/DealsPage'));
const ActivitiesPage = lazy(() => import('@/pages/activities/ActivitiesPage'));
const PipelinePage = lazy(() => import('@/pages/pipeline/PipelinePage'));
const TeamPage = lazy(() => import('@/pages/team/TeamPage'));
const SettingsPage = lazy(() => import('@/pages/settings/SettingsPage'));
const NotFoundPage = lazy(() => import('@/pages/NotFoundPage'));

export default function App() {
  const { isAuthenticated, fetchProfile } = useAuthStore();
  const { addNotification } = useNotificationStore();

  // Fetch user profile on mount if authenticated
  useEffect(() => {
    if (isAuthenticated) {
      fetchProfile();
    }
  }, [isAuthenticated, fetchProfile]);

  // WebSocket for real-time notifications
  useWebSocket({
    path: '/notifications/',
    onMessage: (data) => {
      const notif = data as Notification;
      if (notif?.id) {
        addNotification(notif);
      }
    },
    reconnect: isAuthenticated,
  });

  return (
    <Suspense fallback={<PageSkeleton />}>
      <Routes>
        {/* Auth routes */}
        <Route element={<AuthLayout />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
        </Route>

        {/* Protected routes */}
        <Route element={<PrivateRoute />}>
          <Route element={<AppLayout />}>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/leads" element={<LeadsPage />} />
            <Route path="/leads/:id" element={<LeadDetailPage />} />
            <Route path="/contacts" element={<ContactsPage />} />
            <Route path="/accounts" element={<AccountsPage />} />
            <Route path="/deals" element={<DealsPage />} />
            <Route path="/activities" element={<ActivitiesPage />} />
            <Route path="/pipeline" element={<PipelinePage />} />
            <Route path="/team" element={<TeamPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>
        </Route>

        {/* 404 */}
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </Suspense>
  );
}
