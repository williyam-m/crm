/**
 * Generic CRUD hooks factory — reusable for every module.
 */
import { useQuery, useMutation, useQueryClient, UseQueryOptions } from '@tanstack/react-query';
import apiClient from '@/core/api/client';
import type { PaginatedResponse, ApiResponse } from '@/core/types';
import toast from 'react-hot-toast';
import { getErrorMessage } from '@/shared/utils';

interface ListParams {
  page?: number;
  page_size?: number;
  search?: string;
  ordering?: string;
  [key: string]: unknown;
}

/**
 * useList — paginated list query.
 */
export function useList<T>(
  key: string,
  endpoint: string,
  params?: ListParams,
  options?: Partial<UseQueryOptions<PaginatedResponse<T>>>,
) {
  return useQuery<PaginatedResponse<T>>({
    queryKey: [key, params],
    queryFn: async () => {
      const { data } = await apiClient.get(endpoint, { params });
      return data;
    },
    ...options,
  });
}

/**
 * useDetail — single item query.
 */
export function useDetail<T>(
  key: string,
  endpoint: string,
  id: string | undefined,
  options?: Partial<UseQueryOptions<ApiResponse<T>>>,
) {
  return useQuery<ApiResponse<T>>({
    queryKey: [key, id],
    queryFn: async () => {
      const { data } = await apiClient.get(`${endpoint}${id}/`);
      return data;
    },
    enabled: !!id,
    ...options,
  });
}

/**
 * useCreate — create mutation.
 */
export function useCreate<T, P = Record<string, unknown>>(
  key: string,
  endpoint: string,
  options?: { successMessage?: string },
) {
  const qc = useQueryClient();
  return useMutation<ApiResponse<T>, unknown, P>({
    mutationFn: async (payload) => {
      const { data } = await apiClient.post(endpoint, payload);
      return data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [key] });
      toast.success(options?.successMessage || 'Created successfully');
    },
    onError: (err) => {
      toast.error(getErrorMessage(err));
    },
  });
}

/**
 * useUpdate — update mutation.
 */
export function useUpdate<T, P = Record<string, unknown>>(
  key: string,
  endpoint: string,
  options?: { successMessage?: string },
) {
  const qc = useQueryClient();
  return useMutation<ApiResponse<T>, unknown, { id: string; data: P }>({
    mutationFn: async ({ id, data: payload }) => {
      const { data } = await apiClient.patch(`${endpoint}${id}/`, payload);
      return data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [key] });
      toast.success(options?.successMessage || 'Updated successfully');
    },
    onError: (err) => {
      toast.error(getErrorMessage(err));
    },
  });
}

/**
 * useDelete — delete mutation.
 */
export function useDelete(
  key: string,
  endpoint: string,
  options?: { successMessage?: string },
) {
  const qc = useQueryClient();
  return useMutation<void, unknown, string>({
    mutationFn: async (id) => {
      await apiClient.delete(`${endpoint}${id}/`);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [key] });
      toast.success(options?.successMessage || 'Deleted successfully');
    },
    onError: (err) => {
      toast.error(getErrorMessage(err));
    },
  });
}
