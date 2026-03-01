/**
 * Generic CRUD hooks factory — reusable for every module.
 */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import apiClient from '@/core/api/client';
import toast from 'react-hot-toast';
import { getErrorMessage } from '@/shared/utils';

/**
 * useList — paginated list query.
 */
export function useList(key, endpoint, params, options) {
  return useQuery({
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
export function useDetail(key, endpoint, id, options) {
  return useQuery({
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
export function useCreate(key, endpoint, options) {
  const qc = useQueryClient();
  return useMutation({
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
export function useUpdate(key, endpoint, options) {
  const qc = useQueryClient();
  return useMutation({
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
export function useDelete(key, endpoint, options) {
  const qc = useQueryClient();
  return useMutation({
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
