import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useRuns, useDeleteRun } from '@/hooks/useRuns';
import { EvalLauncher } from '@/components/evaluations/EvalLauncher';
import { RunCard } from '@/components/evaluations/RunCard';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogClose,
} from '@/components/ui/dialog';
import { useToast } from '@/components/ui/toast';
import { Plus } from 'lucide-react';

export default function EvaluationsPage() {
  const { t } = useTranslation();
  const { data: runs, isLoading } = useRuns();
  const deleteRun = useDeleteRun();
  const { addToast } = useToast();
  const [showLauncher, setShowLauncher] = useState(false);

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold">{t('evaluations.title')}</h2>
        <Button onClick={() => setShowLauncher(true)}>
          <Plus className="h-4 w-4 mr-2" />
          {t('evaluations.newEval')}
        </Button>
      </div>

      <Dialog open={showLauncher} onOpenChange={setShowLauncher}>
        <DialogContent className="max-w-md">
          <DialogClose onClose={() => setShowLauncher(false)} />
          <DialogHeader>
            <DialogTitle>{t('evaluations.newEval')}</DialogTitle>
          </DialogHeader>
          <EvalLauncher />
        </DialogContent>
      </Dialog>

      <Card>
        <CardContent className="p-4">
          {isLoading ? (
            <div className="flex justify-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
            </div>
          ) : !runs || runs.length === 0 ? (
            <div className="text-center py-12 text-muted-foreground">
              {t('common.noData')}
            </div>
          ) : (
            <div className="space-y-3">
              {runs.map((run) => (
                <RunCard key={run.id} run={run} />
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}