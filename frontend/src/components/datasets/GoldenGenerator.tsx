import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useConfigs } from '@/hooks/useConfigs';
import { useGenerateGolden } from '@/hooks/useDatasets';
import { Button } from '@/components/ui/button';
import { Select } from '@/components/ui/select';
import { useToast } from '@/components/ui/toast';

export function GoldenGenerator() {
  const { t } = useTranslation();
  const { data: configs } = useConfigs();
  const generateGolden = useGenerateGolden();
  const { addToast } = useToast();

  const [sourceFile, setSourceFile] = useState<File | null>(null);
  const [llmConfigId, setLlmConfigId] = useState<number>(0);
  const [status, setStatus] = useState<string>('');

  const handleSubmit = () => {
    if (!sourceFile || !llmConfigId) return;

    generateGolden.mutate(
      { sourceFile, llmConfigId },
      {
        onSuccess: () => {
          addToast({
            title: t('datasets.generateSuccess'),
            variant: 'success',
          });
          setSourceFile(null);
          setLlmConfigId(0);
          setStatus('processing');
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
        <label className="text-sm font-medium">{t('datasets.sourceFile')}</label>
        <input
          type="file"
          accept=".pdf,.md,.docx,.txt,.csv"
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) setSourceFile(file);
          }}
          className="block w-full text-sm text-muted-foreground file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-primary file:text-primary-foreground hover:file:bg-primary/90 cursor-pointer"
        />
        <p className="text-xs text-muted-foreground">{t('datasets.sourceFileTypes')}</p>
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium">{t('datasets.selectConfig')}</label>
        <Select
          value={llmConfigId || ''}
          onChange={(e) => setLlmConfigId(Number(e.target.value))}
          required
        >
          <option value="">{t('datasets.selectConfig')}</option>
          {configs?.map((config) => (
            <option key={config.id} value={config.id}>
              {config.provider} / {config.model_name}
            </option>
          ))}
        </Select>
      </div>

      <Button
        onClick={handleSubmit}
        disabled={!sourceFile || !llmConfigId || generateGolden.isPending}
      >
        {generateGolden.isPending
          ? t('common.loading')
          : t('datasets.generateGolden')}
      </Button>

      {status && (
        <div className="p-3 rounded-md bg-muted text-sm">
          {t('datasets.goldenStatus')}: {t(`status.${status}`)}
        </div>
      )}
    </div>
  );
}