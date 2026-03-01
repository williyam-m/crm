/**
 * Shared utility functions.
 */
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';
import { format, formatDistanceToNow, parseISO } from 'date-fns';
import { APP_CONFIG } from '@/core/config';

/** Merge tailwind classes safely */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** Format a date string */
export function formatDate(dateStr: string | null | undefined): string {
  if (!dateStr) return '—';
  try {
    return format(parseISO(dateStr), APP_CONFIG.DATE_FORMAT);
  } catch {
    return dateStr;
  }
}

/** Format a datetime string */
export function formatDateTime(dateStr: string | null | undefined): string {
  if (!dateStr) return '—';
  try {
    return format(parseISO(dateStr), APP_CONFIG.DATETIME_FORMAT);
  } catch {
    return dateStr;
  }
}

/** Relative time */
export function timeAgo(dateStr: string | null | undefined): string {
  if (!dateStr) return '';
  try {
    return formatDistanceToNow(parseISO(dateStr), { addSuffix: true });
  } catch {
    return dateStr;
  }
}

/** Format currency */
export function formatCurrency(amount: number | null | undefined, currency = 'USD'): string {
  if (amount == null) return '—';
  return new Intl.NumberFormat('en-US', { style: 'currency', currency }).format(amount);
}

/** Format number with commas */
export function formatNumber(n: number | null | undefined): string {
  if (n == null) return '—';
  return new Intl.NumberFormat('en-US').format(n);
}

/** Truncate text */
export function truncate(str: string, len = 50): string {
  if (!str) return '';
  return str.length > len ? str.slice(0, len) + '...' : str;
}

/** Get initials from a name */
export function getInitials(name: string | null | undefined): string {
  if (!name) return '?';
  return name
    .split(' ')
    .map((p) => p[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);
}

/** Build query string from object */
export function buildQueryString(params: Record<string, unknown>): string {
  const sp = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '') {
      sp.set(k, String(v));
    }
  });
  return sp.toString();
}

/** Extract error message from API error */
export function getErrorMessage(error: unknown): string {
  if (!error) return 'An unknown error occurred';
  if (typeof error === 'string') return error;
  const err = error as Record<string, unknown>;
  if (err.response) {
    const data = (err.response as Record<string, unknown>).data as Record<string, unknown>;
    if (data?.message) return String(data.message);
    if (data?.detail) return String(data.detail);
    if (data?.non_field_errors) return String((data.non_field_errors as string[])[0]);
    // field errors
    const fieldErrors = Object.entries(data || {})
      .filter(([k]) => !['message', 'success', 'meta'].includes(k))
      .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(', ') : v}`)
      .join('; ');
    if (fieldErrors) return fieldErrors;
  }
  if (err.message) return String(err.message);
  return 'An unknown error occurred';
}

/** Debounce */
export function debounce<T extends (...args: unknown[]) => void>(fn: T, ms: number): T {
  let timer: ReturnType<typeof setTimeout>;
  return ((...args: unknown[]) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  }) as T;
}

/** Status color map */
export function getStatusColor(status: string): string {
  const map: Record<string, string> = {
    new: 'bg-blue-100 text-blue-800',
    contacted: 'bg-yellow-100 text-yellow-800',
    qualified: 'bg-green-100 text-green-800',
    lost: 'bg-red-100 text-red-800',
    converted: 'bg-purple-100 text-purple-800',
    open: 'bg-blue-100 text-blue-800',
    won: 'bg-green-100 text-green-800',
    closed: 'bg-gray-100 text-gray-800',
    active: 'bg-green-100 text-green-800',
    inactive: 'bg-gray-100 text-gray-800',
    pending: 'bg-yellow-100 text-yellow-800',
    completed: 'bg-green-100 text-green-800',
    cancelled: 'bg-red-100 text-red-800',
  };
  return map[status?.toLowerCase()] || 'bg-gray-100 text-gray-800';
}
