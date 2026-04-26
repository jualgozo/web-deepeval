import axios from 'axios';
import type {
  LLMConfig,
  Dataset,
  Run,
  GoldenGeneration,
  CreateConfigPayload,
  CreateRunPayload,
} from '@/types';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.detail || error.message || 'An unexpected error occurred';
    return Promise.reject(new Error(message));
  }
);

export const configsApi = {
  getAll: (): Promise<LLMConfig[]> => api.get('/configs').then((r) => r.data),

  get: (id: number): Promise<LLMConfig> => api.get(`/configs/${id}`).then((r) => r.data),

  create: (data: CreateConfigPayload): Promise<LLMConfig> =>
    api.post('/configs', data).then((r) => r.data),

  update: (id: number, data: Partial<CreateConfigPayload>): Promise<LLMConfig> =>
    api.put(`/configs/${id}`, data).then((r) => r.data),

  delete: (id: number): Promise<void> => api.delete(`/configs/${id}`).then(() => {}),
};

export const datasetsApi = {
  getAll: (): Promise<Dataset[]> => api.get('/datasets').then((r) => r.data),

  get: (id: number): Promise<Dataset> => api.get(`/datasets/${id}`).then((r) => r.data),

  upload: (file: File): Promise<Dataset> => {
    const formData = new FormData();
    formData.append('file', file);
    return api
      .post('/datasets/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      .then((r) => r.data);
  },

  generateGolden: (sourceFile: File, llmConfigId: number): Promise<GoldenGeneration> => {
    const formData = new FormData();
    formData.append('source_file', sourceFile);
    formData.append('llm_config_id', String(llmConfigId));
    return api
      .post('/datasets/generate-golden', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      .then((r) => r.data);
  },

  delete: (id: number): Promise<void> => api.delete(`/datasets/${id}`).then(() => {}),
};

export const runsApi = {
  getAll: (): Promise<Run[]> => api.get('/runs').then((r) => r.data),

  get: (id: number): Promise<Run> => api.get(`/runs/${id}`).then((r) => r.data),

  create: (data: CreateRunPayload): Promise<Run> => api.post('/runs', data).then((r) => r.data),

  delete: (id: number): Promise<void> => api.delete(`/runs/${id}`).then(() => {}),
};

export default api;