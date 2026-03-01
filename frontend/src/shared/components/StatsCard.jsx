/**
 * StatsCard — dashboard metric card.
 */
import { cn } from '@/shared/utils';

export function StatsCard({ title, value, icon, change, changeType = 'neutral', className }) {
  return (
    <div className={cn('card flex items-start justify-between', className)}>
      <div>
        <p className="text-sm font-medium text-gray-500">{title}</p>
        <p className="mt-1 text-3xl font-bold text-gray-900">{value}</p>
        {change && (
          <p
            className={cn(
              'mt-1 text-sm font-medium',
              changeType === 'positive' && 'text-green-600',
              changeType === 'negative' && 'text-red-600',
              changeType === 'neutral' && 'text-gray-500',
            )}
          >
            {change}
          </p>
        )}
      </div>
      <div className="rounded-lg bg-primary-50 p-3 text-primary-600">{icon}</div>
    </div>
  );
}
