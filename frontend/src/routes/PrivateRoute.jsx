/**
 * PrivateRoute — redirects unauthenticated users to login.
 */
import { Navigate, Outlet } from 'react-router-dom';
import { useAuthStore } from '@/core/stores';

export function PrivateRoute() {
  const { isAuthenticated } = useAuthStore();

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}
