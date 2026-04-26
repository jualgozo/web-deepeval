import { useTranslation } from 'react-i18next';
import { useRuns, useConfigs, useDatasets } from '@/hooks';
import { StatsCards } from '@/components/dashboard/StatsCards';
import { ScoreChart } from '@/components/dashboard/ScoreChart';
import { RunCard } from '@/components/evaluations/RunCard';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { formatScore } from '@/lib/utils';

export default function DashboardPage() {
  const { t } = useTranslation();
  const { data: runs, isLoading: runsLoading } = useRuns();
  const { data: configs } = useConfigs();
  const { data: datasets } = useDatasets();

  const completedRuns = (runs || []).filter((r) => r.status === 'completed');
  const avgScore =
    completedRuns.length > 0
      ? completedRuns.reduce((sum, r) => sum + (r.overall_score || 0), 0) / completedRuns.length
      : null;

  const chartData = completedRuns
    .sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime())
    .map((run) => ({
      date: run.created_at,
      score: run.overall_score || 0,
      name: `Run #${run.id}`,
    }));

  const recentRuns = (runs || []).slice(0, 5);

  return (
    <div className="space-y-6">
      <StatsCards
        totalRuns={(runs || []).length}
        avgScore={avgScore}
        activeConfigs={(configs || []).length}
        datasetsCount={(datasets || []).length}
      />

      <ScoreChart data={chartData} />

      <Card>
        <CardHeader>
          <CardTitle>{t('dashboard.recentRuns')}</CardTitle>
        </CardHeader>
        <CardContent>
          {runsLoading ? (
            <div className="flex justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
            </div>
          ) : recentRuns.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              {t('common.noData')}
            </div>
          ) : (
            <div className="space-y-3">
              {recentRuns.map((run) => (
                <RunCard key={run.id} run={run} />
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}