import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useConfigs, useDeleteConfig } from '@/hooks/useConfigs';
import { ConfigForm } from '@/components/configs/ConfigForm';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogClose,
  DialogFooter,
} from '@/components/ui/dialog';
import {
  Table,
  TableHeader,
  TableBody,
  TableRow,
  TableHead,
  TableCell,
} from '@/components/ui/table';
import { useToast } from '@/components/ui/toast';
import { maskApiKey } from '@/lib/utils';
import { Plus, Trash2, Edit } from 'lucide-react';
import type { LLMConfig } from '@/types';

export default function ConfigsPage() {
  const { t } = useTranslation();
  const { data: configs, isLoading } = useConfigs();
  const deleteConfig = useDeleteConfig();
  const { addToast } = useToast();

  const [showForm, setShowForm] = useState(false);
  const [editingConfig, setEditingConfig] = useState<LLMConfig | null>(null);
  const [deleteConfirmId, setDeleteConfirmId] = useState<number | null>(null);

  const handleEdit = (config: LLMConfig) => {
    setEditingConfig(config);
    setShowForm(true);
  };

  const handleDelete = (id: number) => {
    deleteConfig.mutate(id, {
      onSuccess: () => {
        addToast({ title: t('configs.deleteSuccess'), variant: 'success' });
        setDeleteConfirmId(null);
      },
      onError: (error) => {
        addToast({ title: error.message, variant: 'destructive' });
      },
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold">{t('configs.title')}</h2>
        <Button onClick={() => { setEditingConfig(null); setShowForm(true); }}>
          <Plus className="h-4 w-4 mr-2" />
          {t('configs.addConfig')}
        </Button>
      </div>

      <Dialog open={showForm} onOpenChange={setShowForm}>
        <DialogContent className="max-w-md">
          <DialogClose onClose={() => setShowForm(false)} />
          <DialogHeader>
            <DialogTitle>
              {editingConfig ? t('configs.editConfig') : t('configs.addConfig')}
            </DialogTitle>
          </DialogHeader>
          <ConfigForm
            config={editingConfig}
            onClose={() => setShowForm(false)}
          />
        </DialogContent>
      </Dialog>

      <Dialog
        open={deleteConfirmId !== null}
        onOpenChange={(open) => { if (!open) setDeleteConfirmId(null); }}
      >
        <DialogContent className="max-w-sm">
          <DialogHeader>
            <DialogTitle>{t('common.deleteConfirm')}</DialogTitle>
          </DialogHeader>
          <DialogFooter>
            <Button variant="outline" onClick={() => setDeleteConfirmId(null)}>
              {t('common.cancel')}
            </Button>
            <Button
              variant="destructive"
              onClick={() => {
                if (deleteConfirmId !== null) handleDelete(deleteConfirmId);
              }}
            >
              {t('common.delete')}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Card>
        <CardContent className="p-0">
          {isLoading ? (
            <div className="flex justify-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
            </div>
          ) : !configs || configs.length === 0 ? (
            <div className="text-center py-12 text-muted-foreground">
              {t('common.noData')}
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>{t('configs.provider')}</TableHead>
                  <TableHead>{t('configs.model')}</TableHead>
                  <TableHead>{t('configs.apiKey')}</TableHead>
                  <TableHead>{t('configs.baseUrl')}</TableHead>
                  <TableHead>Default</TableHead>
                  <TableHead className="text-right">{t('common.actions')}</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {configs.map((config) => (
                  <TableRow key={config.id}>
                    <TableCell className="font-medium">{config.provider}</TableCell>
                    <TableCell>{config.model_name}</TableCell>
                    <TableCell className="font-mono text-xs">
                      {maskApiKey(config.api_key)}
                    </TableCell>
                    <TableCell className="text-muted-foreground">
                      {config.base_url || '—'}
                    </TableCell>
                    <TableCell>
                      {config.is_default && (
                        <Badge variant="success">Default</Badge>
                      )}
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex justify-end gap-2">
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => handleEdit(config)}
                        >
                          <Edit className="h-4 w-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => setDeleteConfirmId(config.id)}
                        >
                          <Trash2 className="h-4 w-4 text-destructive" />
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}