import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { datasetsApi } from '@/lib/api';
import type { GenerateGoldenPayload } from '@/types';

export function useDatasets() {
  return useQuery({
    queryKey: ['datasets'],
    queryFn: datasetsApi.getAll,
  });
}

export function useDataset(id: number) {
  return useQuery({
    queryKey: ['datasets', id],
    queryFn: () => datasetsApi.get(id),
    enabled: !!id,
  });
}

export function useUploadDataset() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (file: File) => datasetsApi.upload(file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
    },
  });
}

export function useGenerateGolden() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ sourceFile, llmConfigId }: GenerateGoldenPayload) =>
      datasetsApi.generateGolden(sourceFile, llmConfigId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
    },
  });
}

export function useDeleteDataset() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => datasetsApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
    },
  });
}