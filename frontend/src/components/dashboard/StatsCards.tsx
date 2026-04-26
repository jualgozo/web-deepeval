import { useTranslation } from 'react-i18next';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Activity, BarChart3, Settings, Database } from 'lucide-react';

interface StatItem {
  label: string;
  value: string | number;
  icon: React.ReactNode;
}

interface StatsCardsProps {
  totalRuns: number;
  avgScore: number | null;
  activeConfigs: number;
  datasetsCount: number;
}

export function StatsCards({ totalRuns, avgScore, activeConfigs, datasetsCount }: StatsCardsProps) {
  const { t } = useTranslation();

  const stats: StatItem[] = [
    {
      label: t('dashboard.totalRuns'),
      value: totalRuns,
      icon: <Activity className="h-5 w-5 text-blue-500" />,
    },
    {
      label: t('dashboard.avgScore'),
      value: avgScore !== null ? `${(avgScore * 100).toFixed(1)}%` : '—',
      icon: <BarChart3 className="h-5 w-5 text-emerald-500" />,
    },
    {
      label: t('dashboard.activeConfigs'),
      value: activeConfigs,
      icon: <Settings className="h-5 w-5 text-purple-500" />,
    },
    {
      label: t('dashboard.datasetsCount'),
      value: datasetsCount,
      icon: <Database className="h-5 w-5 text-orange-500" />,
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {stats.map((stat) => (
        <Card key={stat.label}>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">{stat.label}</CardTitle>
            {stat.icon}
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stat.value}</div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}