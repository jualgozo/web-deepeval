import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useCreateConfig, useUpdateConfig } from '@/hooks/useConfigs';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Select } from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { PROVIDERS } from '@/lib/utils';
import type { LLMConfig } from '@/types';

interface ConfigFormProps {
  config?: LLMConfig | null;
  onClose: () => void;
}

export function ConfigForm({ config, onClose }: ConfigFormProps) {
  const { t } = useTranslation();
  const createConfig = useCreateConfig();
  const updateConfig = useUpdateConfig();

  const [provider, setProvider] = useState(config?.provider || '');
  const [modelName, setModelName] = useState(config?.model_name || '');
  const [apiKey, setApiKey] = useState(config?.api_key || '');
  const [baseUrl, setBaseUrl] = useState(config?.base_url || '');
  const [isDefault, setIsDefault] = useState(config?.is_default || false);

  const isEditing = !!config;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    const payload = {
      provider,
      model_name: modelName,
      api_key: apiKey,
      base_url: baseUrl || undefined,
      is_default: isDefault,
    };

    if (isEditing && config) {
      updateConfig.mutate(
        { id: config.id, data: payload },
        { onSuccess: onClose }
      );
    } else {
      createConfig.mutate(payload, { onSuccess: onClose });
    }
  };

  const isLoading = createConfig.isPending || updateConfig.isPending;

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="space-y-2">
        <label className="text-sm font-medium">{t('configs.provider')}</label>
        <Select value={provider} onChange={(e) => setProvider(e.target.value)} required>
          <option value="">{t('configs.providerPlaceholder')}</option>
          {PROVIDERS.map((p) => (
            <option key={p.value} value={p.value}>
              {p.label}
            </option>
          ))}
        </Select>
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium">{t('configs.model')}</label>
        <Input
          value={modelName}
          onChange={(e) => setModelName(e.target.value)}
          placeholder={t('configs.modelPlaceholder')}
          required
        />
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium">{t('configs.apiKey')}</label>
        <Input
          type="password"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
          placeholder={t('configs.apiKeyPlaceholder')}
          required={!isEditing}
        />
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium">{t('configs.baseUrl')}</label>
        <Input
          value={baseUrl}
          onChange={(e) => setBaseUrl(e.target.value)}
          placeholder={t('configs.baseUrlPlaceholder')}
        />
      </div>

      <div className="flex items-center gap-2">
        <Checkbox
          checked={isDefault}
          onCheckedChange={setIsDefault}
          id="is-default"
        />
        <label htmlFor="is-default" className="text-sm font-medium cursor-pointer">
          {t('configs.isDefault')}
        </label>
      </div>

      <div className="flex justify-end gap-2 pt-4">
        <Button type="button" variant="outline" onClick={onClose}>
          {t('common.cancel')}
        </Button>
        <Button type="submit" disabled={isLoading}>
          {isLoading ? t('common.loading') : t('common.save')}
        </Button>
      </div>
    </form>
  );
}