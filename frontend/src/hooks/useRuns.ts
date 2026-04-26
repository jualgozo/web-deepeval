import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { runsApi } from '@/lib/api';
import type { CreateRunPayload } from '@/types';

export function useRuns() {
  return useQuery({
    queryKey: ['runs'],
    queryFn: runsApi.getAll,
    refetchInterval: (query) => {
      const data = query.state.data;
      if (data && data.some((run) => run.status === 'running' || run.status === 'pending')) {
        return 3000;
      }
      return false;
    },
  });
}

export function useRun(id: number) {
  return useQuery({
    queryKey: ['runs', id],
    queryFn: () => runsApi.get(id),
    enabled: !!id,
    refetchInterval: (query) => {
      const data = query.state.data;
      if (data && (data.status === 'running' || data.status === 'pending')) {
        return 3000;
      }
      return false;
    },
  });
}

export function useCreateRun() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateRunPayload) => runsApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['runs'] });
    },
  });
}

export function useDeleteRun() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => runsApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['runs'] });
    },
  });
}