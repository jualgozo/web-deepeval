import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useDatasets, useDeleteDataset } from '@/hooks/useDatasets';
import { DatasetUpload } from '@/components/datasets/DatasetUpload';
import { GoldenGenerator } from '@/components/datasets/GoldenGenerator';
import { Tabs, TabsList, TabsTrigger, TabsContent } from '@/components/ui/tabs';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import {
  Table,
  TableHeader,
  TableBody,
  TableRow,
  TableHead,
  TableCell,
} from '@/components/ui/table';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from '@/components/ui/dialog';
import { useToast } from '@/components/ui/toast';
import { formatDate } from '@/lib/utils';
import { Trash2, Upload, Sparkles } from 'lucide-react';

export default function DatasetsPage() {
  const { t } = useTranslation();
  const { data: datasets, isLoading } = useDatasets();
  const deleteDataset = useDeleteDataset();
  const { addToast } = useToast();
  const [activeTab, setActiveTab] = useState('my-datasets');
  const [deleteConfirmId, setDeleteConfirmId] = useState<number | null>(null);

  const handleDelete = (id: number) => {
    deleteDataset.mutate(id, {
      onSuccess: () => {
        addToast({ title: t('datasets.deleteSuccess'), variant: 'success' });
        setDeleteConfirmId(null);
      },
      onError: (error) => {
        addToast({ title: error.message, variant: 'destructive' });
      },
    });
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">{t('datasets.title')}</h2>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          <TabsTrigger value="my-datasets">
            <Upload className="h-4 w-4 mr-2" />
            {t('datasets.myDatasets')}
          </TabsTrigger>
          <TabsTrigger value="golden-generator">
            <Sparkles className="h-4 w-4 mr-2" />
            {t('datasets.goldenGenerator')}
          </TabsTrigger>
        </TabsList>

        <TabsContent value="my-datasets">
          <div className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>{t('datasets.uploadDataset')}</CardTitle>
              </CardHeader>
              <CardContent>
                <DatasetUpload />
              </CardContent>
            </Card>

            <Card>
              <CardContent className="p-0">
                {isLoading ? (
                  <div className="flex justify-center py-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
                  </div>
                ) : !datasets || datasets.length === 0 ? (
                  <div className="text-center py-12 text-muted-foreground">
                    {t('common.noData')}
                  </div>
                ) : (
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>{t('common.name')}</TableHead>
                        <TableHead>{t('common.type')}</TableHead>
                        <TableHead>{t('common.created')}</TableHead>
                        <TableHead className="text-right">{t('common.actions')}</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {datasets.map((ds) => (
                        <TableRow key={ds.id}>
                          <TableCell className="font-medium">{ds.name}</TableCell>
                          <TableCell>
                            <Badge variant="secondary">{ds.type}</Badge>
                          </TableCell>
                          <TableCell className="text-muted-foreground">
                            {formatDate(ds.created_at)}
                          </TableCell>
                          <TableCell className="text-right">
                            <Button
                              variant="ghost"
                              size="icon"
                              onClick={() => setDeleteConfirmId(ds.id)}
                            >
                              <Trash2 className="h-4 w-4 text-destructive" />
                            </Button>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                )}
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="golden-generator">
          <Card>
            <CardHeader>
              <CardTitle>{t('datasets.generateGolden')}</CardTitle>
            </CardHeader>
            <CardContent>
              <GoldenGenerator />
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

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
    </div>
  );
}