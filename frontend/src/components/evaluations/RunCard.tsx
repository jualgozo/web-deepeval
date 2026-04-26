import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { formatScore, formatDate } from '@/lib/utils';
import type { Run } from '@/types';

interface RunCardProps {
  run: Run;
}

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

export function RunCard({ run }: RunCardProps) {
  const { t } = useTranslation();
  const navigate = useNavigate();

  return (
    <Card
      className="cursor-pointer hover:border-primary/50 transition-colors"
      onClick={() => navigate(`/evaluations/${run.id}`)}
    >
      <CardContent className="p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="text-sm font-mono text-muted-foreground">
              #{run.id}
            </div>
            <div>
              <div className="text-sm font-medium">
                {run.dataset?.name || `Dataset #${run.dataset_id}`}
              </div>
              <div className="text-xs text-muted-foreground">
                {run.config?.provider}/{run.config?.model_name || `Config #${run.config_id}`}
              </div>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <Badge variant={getStatusVariant(run.status)}>
              {t(`status.${run.status}`)}
            </Badge>
            <div className="text-sm font-medium">
              {run.overall_score !== null ? formatScore(run.overall_score) : '—'}
            </div>
            <div className="text-xs text-muted-foreground">
              {formatDate(run.created_at)}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}