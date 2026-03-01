/**
 * AuthLayout — centered layout for login/register.
 */
import { Outlet, Navigate } from 'react-router-dom';
import { useAuthStore } from '@/core/stores';

export function AuthLayout() {
  const { isAuthenticated } = useAuthStore();

  if (isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-primary-50 via-white to-primary-50">
      <div className="w-full max-w-md">
        <div className="mb-8 text-center">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-primary-600 text-white font-bold text-xl">
            C
          </div>
          <h1 className="mt-4 text-2xl font-bold text-gray-900">CRM Platform</h1>
          <p className="mt-1 text-sm text-gray-500">Manage your business relationships</p>
        </div>
        <div className="card">
          <Outlet />
        </div>
      </div>
    </div>
  );
}
