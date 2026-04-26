import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useConfigs, useDatasets } from '@/hooks';
import { useCreateRun } from '@/hooks/useRuns';
import { Button } from '@/components/ui/button';
import { Select } from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { METRICS } from '@/lib/utils';
import { useToast } from '@/components/ui/toast';
import { Play } from 'lucide-react';

export function EvalLauncher() {
  const { t } = useTranslation();
  const { data: configs } = useConfigs();
  const { data: datasets } = useDatasets();
  const createRun = useCreateRun();
  const { addToast } = useToast();

  const [datasetId, setDatasetId] = useState<number>(0);
  const [configId, setConfigId] = useState<number>(0);
  const [selectedMetrics, setSelectedMetrics] = useState<string[]>([...METRICS]);

  const toggleMetric = (metric: string) => {
    setSelectedMetrics((prev) =>
      prev.includes(metric)
        ? prev.filter((m) => m !== metric)
        : [...prev, metric]
    );
  };

  const handleSubmit = () => {
    if (!datasetId || !configId || selectedMetrics.length === 0) return;

    createRun.mutate(
      {
        dataset_id: datasetId,
        config_id: configId,
        metrics: selectedMetrics,
      },
      {
        onSuccess: () => {
          addToast({
            title: t('evaluations.runCreated'),
            variant: 'success',
          });
          setDatasetId(0);
          setConfigId(0);
          setSelectedMetrics([...METRICS]);
        },
        onError: (error) => {
          addToast({
            title: error.message || t('errors.generic'),
            variant: 'destructive',
          });
        },
      }
    );
  };

  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <label className="text-sm font-medium">{t('evaluations.selectDataset')}</label>
        <Select
          value={datasetId || ''}
          onChange={(e) => setDatasetId(Number(e.target.value))}
        >
          <option value="">{t('evaluations.selectDataset')}</option>
          {datasets?.map((ds) => (
            <option key={ds.id} value={ds.id}>
              {ds.name}
            </option>
          ))}
        </Select>
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium">{t('evaluations.selectConfig')}</label>
        <Select
          value={configId || ''}
          onChange={(e) => setConfigId(Number(e.target.value))}
        >
          <option value="">{t('evaluations.selectConfig')}</option>
          {configs?.map((cfg) => (
            <option key={cfg.id} value={cfg.id}>
              {cfg.provider} / {cfg.model_name}
            </option>
          ))}
        </Select>
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium">{t('evaluations.selectMetrics')}</label>
        <div className="grid grid-cols-2 gap-2">
          {METRICS.map((metric) => (
            <label key={metric} className="flex items-center gap-2 cursor-pointer">
              <Checkbox
                checked={selectedMetrics.includes(metric)}
                onCheckedChange={() => toggleMetric(metric)}
              />
              <span className="text-sm">{t(`metrics.${metric.charAt(0).toLowerCase() + metric.slice(1)}`)}</span>
            </label>
          ))}
        </div>
      </div>

      <Button
        onClick={handleSubmit}
        disabled={!datasetId || !configId || selectedMetrics.length === 0 || createRun.isPending}
      >
        <Play className="h-4 w-4 mr-2" />
        {createRun.isPending ? t('common.loading') : t('evaluations.newEval')}
      </Button>

      {createRun.isError && (
        <p className="text-sm text-destructive">{createRun.error.message}</p>
      )}
    </div>
  );
}