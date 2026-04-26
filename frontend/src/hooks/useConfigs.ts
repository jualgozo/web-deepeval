import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { configsApi } from '@/lib/api';
import type { CreateConfigPayload } from '@/types';

export function useConfigs() {
  return useQuery({
    queryKey: ['configs'],
    queryFn: configsApi.getAll,
  });
}

export function useConfig(id: number) {
  return useQuery({
    queryKey: ['configs', id],
    queryFn: () => configsApi.get(id),
    enabled: !!id,
  });
}

export function useCreateConfig() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateConfigPayload) => configsApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['configs'] });
    },
  });
}

export function useUpdateConfig() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<CreateConfigPayload> }) =>
      configsApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['configs'] });
    },
  });
}

export function useDeleteConfig() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => configsApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['configs'] });
    },
  });
}