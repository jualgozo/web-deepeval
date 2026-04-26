import { useParams, Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useRun } from '@/hooks/useRuns';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import {
  Table,
  TableHeader,
  TableBody,
  TableRow,
  TableHead,
  TableCell,
} from '@/components/ui/table';
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer,
} from 'recharts';
import { formatScore, formatDate } from '@/lib/utils';
import { ArrowLeft, ExternalLink } from 'lucide-react';

function getStatusVariant(status: string): 'default' | 'success' | 'warning' | 'destructive' {
  switch (status) {
    case 'completed':
      return 'success';
    case 'running':
      return 'warning';
    case 'pending':
      return 'default';
    case 'failed':
      return 'destructive';
    default:
      return 'default';
  }
}

export default function RunDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { t } = useTranslation();
  const { data: run, isLoading } = useRun(Number(id));

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
      </div>
    );
  }

  if (!run) {
    return (
      <div className="text-center py-12 text-muted-foreground">
        {t('common.noData')}
      </div>
    );
  }

  const metricsData = run.metrics_used.map((metric) => {
    const metricResults = (run.detailed_results || []).filter(
      (r: any) => r.metric_name === metric
    );
    const avgScore =
      metricResults.length > 0
        ? metricResults.reduce((sum: number, r: any) => sum + r.score, 0) / metricResults.length
        : 0;
    return {
      metric: metric.replace(/([A-Z])/g, ' $1').trim(),
      score: Math.round(avgScore * 100),
      fullMark: 100,
    };
  });

  const detailedResults = run.detailed_results || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link to="/evaluations">
          <Button variant="ghost" size="icon">
            <ArrowLeft className="h-5 w-5" />
          </Button>
        </Link>
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <h2 className="text-2xl font-bold">
              {t('evaluations.runDetail')} #{run.id}
            </h2>
            <Badge variant={getStatusVariant(run.status)}>
              {t(`status.${run.status}`)}
            </Badge>
          </div>
          <div className="text-sm text-muted-foreground mt-1">
            {run.config?.provider}/{run.config?.model_name} • {run.dataset?.name || `Dataset #${run.dataset_id}`}
          </div>
        </div>
        <Card className="inline-block">
          <CardContent className="p-4 text-center">
            <div className="text-xs text-muted-foreground">{t('evaluations.overallScore')}</div>
            <div className="text-3xl font-bold">
              {formatScore(run.overall_score)}
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm">{t('common.date')}</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-1 text-sm">
              <div>
                <span className="text-muted-foreground">{t('common.created')}: </span>
                {formatDate(run.created_at)}
              </div>
              {run.completed_at && (
                <div>
                  <span className="text-muted-foreground">Completed: </span>
                  {formatDate(run.completed_at)}
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-sm">{t('evaluations.selectMetrics')}</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-2">
              {run.metrics_used.map((metric) => (
                <Badge key={metric} variant="secondary">
                  {t(`metrics.${metric.charAt(0).toLowerCase() + metric.slice(1)}`)}
                </Badge>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {metricsData.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>{t('evaluations.metricsBreakdown')}</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={400}>
              <RadarChart data={metricsData}>
                <PolarGrid stroke="hsl(var(--border))" />
                <PolarAngleAxis
                  dataKey="metric"
                  stroke="hsl(var(--muted-foreground))"
                  fontSize={12}
                />
                <PolarRadiusAxis
                  angle={30}
                  domain={[0, 100]}
                  stroke="hsl(var(--muted-foreground))"
                  fontSize={10}
                />
                <Radar
                  name="Score"
                  dataKey="score"
                  stroke="hsl(var(--primary))"
                  fill="hsl(var(--primary))"
                  fillOpacity={0.3}
                />
              </RadarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}

      {detailedResults.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>{t('evaluations.detailedResults')}</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>{t('evaluations.input')}</TableHead>
                    <TableHead>{t('evaluations.actualOutput')}</TableHead>
                    <TableHead>Score</TableHead>
                    <TableHead>Metric</TableHead>
                    <TableHead>{t('evaluations.reason')}</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {detailedResults.map((result: any, index: number) => (
                    <TableRow key={index}>
                      <TableCell className="max-w-xs truncate">
                        {result.input || '—'}
                      </TableCell>
                      <TableCell className="max-w-xs truncate">
                        {result.actual_output || '—'}
                      </TableCell>
                      <TableCell>
                        <Badge variant={result.success ? 'success' : 'destructive'}>
                          {result.score !== undefined ? formatScore(result.score) : '—'}
                        </Badge>
                      </TableCell>
                      <TableCell>{result.metric_name}</TableCell>
                      <TableCell className="max-w-xs truncate">
                        {result.reason || '—'}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      )}

      {run.error_log && (
        <Card>
          <CardHeader>
            <CardTitle>{t('evaluations.errorLog')}</CardTitle>
          </CardHeader>
          <CardContent>
            <pre className="text-sm text-destructive bg-destructive/10 p-4 rounded-md overflow-x-auto whitespace-pre-wrap">
              {run.error_log}
            </pre>
          </CardContent>
        </Card>
      )}
    </div>
  );
}