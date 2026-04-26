export interface LLMConfig {
  id: number;
  provider: string;
  model_name: string;
  api_key: string;
  base_url: string | null;
  is_default: boolean;
  created_at: string;
}

export interface Dataset {
  id: number;
  name: string;
  description: string | null;
  type: string;
  file_path: string;
  created_at: string;
}

export interface Run {
  id: number;
  dataset_id: number;
  config_id: number;
  status: 'pending' | 'running' | 'completed' | 'failed';
  overall_score: number | null;
  metrics_used: string[];
  detailed_results: DetailedResult[];
  error_log: string | null;
  created_at: string;
  completed_at: string | null;
  dataset?: Dataset;
  config?: LLMConfig;
}

export interface DetailedResult {
  input: string;
  actual_output: string;
  expected_output: string;
  context: string[];
  success: boolean;
  score: number;
  metric_name: string;
  reason: string;
  error?: string;
}

export interface GoldenGeneration {
  id: number;
  source_file: string;
  status: 'processing' | 'completed' | 'failed';
  sample_count: number;
  llm_config_id: number;
  dataset_id: number | null;
  created_at: string;
}

export interface CreateConfigPayload {
  provider: string;
  model_name: string;
  api_key: string;
  base_url?: string;
  is_default?: boolean;
}

export interface CreateRunPayload {
  dataset_id: number;
  config_id: number;
  metrics: string[];
}

export interface GenerateGoldenPayload {
  sourceFile: File;
  llmConfigId: number;
}