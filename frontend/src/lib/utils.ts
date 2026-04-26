import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function maskApiKey(key: string): string {
  if (!key) return '';
  if (key.length <= 8) return '••••••••';
  return key.slice(0, 4) + '••••••••' + key.slice(-4);
}

export function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function formatScore(score: number | null): string {
  if (score === null || score === undefined) return '—';
  return (score * 100).toFixed(1) + '%';
}

export const METRICS = [
  'Faithfulness',
  'AnswerRelevancy',
  'ContextualPrecision',
  'ContextualRecall',
  'ContextualRelevancy',
  'Hallucination',
  'Toxicity',
  'Bias',
] as const;

export type MetricName = typeof METRICS[number];

export const PROVIDERS = [
  { value: 'openai', label: 'OpenAI' },
  { value: 'anthropic', label: 'Anthropic' },
  { value: 'gemini', label: 'Gemini' },
  { value: 'ollama', label: 'Ollama' },
] as const;