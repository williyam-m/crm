/**
 * NotFound page — 404.
 */
import { Link } from 'react-router-dom';
import { Button } from '@/shared/components';
import { Home } from 'lucide-react';

export default function NotFoundPage() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-50">
      <div className="text-center">
        <p className="text-7xl font-bold text-primary-600">404</p>
        <h1 className="mt-4 text-2xl font-bold text-gray-900">Page not found</h1>
        <p className="mt-2 text-gray-500">The page you're looking for doesn't exist or has been moved.</p>
        <Link to="/" className="mt-6 inline-block">
          <Button icon={<Home className="h-4 w-4" />}>Go Home</Button>
        </Link>
      </div>
    </div>
  );
}
