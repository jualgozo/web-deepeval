import { useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { ChevronRight } from 'lucide-react';

const routeTitles: Record<string, string> = {
  '/': 'nav.dashboard',
  '/configs': 'nav.configs',
  '/datasets': 'nav.datasets',
  '/evaluations': 'nav.evaluations',
};

export function Header() {
  const { t } = useTranslation();
  const location = useLocation();

  const getTitle = () => {
    if (location.pathname.startsWith('/evaluations/') && location.pathname !== '/evaluations') {
      return t('evaluations.runDetail');
    }
    return t(routeTitles[location.pathname] || 'nav.dashboard');
  };

  const getBreadcrumbs = () => {
    const crumbs = [{ label: t('nav.dashboard'), path: '/' }];

    if (location.pathname === '/configs') {
      crumbs.push({ label: t('nav.configs'), path: '/configs' });
    } else if (location.pathname === '/datasets') {
      crumbs.push({ label: t('nav.datasets'), path: '/datasets' });
    } else if (location.pathname === '/evaluations') {
      crumbs.push({ label: t('nav.evaluations'), path: '/evaluations' });
    } else if (location.pathname.startsWith('/evaluations/')) {
      crumbs.push({ label: t('nav.evaluations'), path: '/evaluations' });
      crumbs.push({ label: t('evaluations.runDetail'), path: location.pathname });
    }

    return crumbs;
  };

  const breadcrumbs = getBreadcrumbs();

  return (
    <header className="h-14 border-b border-border bg-card flex items-center px-6 sticky top-0 z-10">
      <nav className="flex items-center gap-1 text-sm text-muted-foreground">
        {breadcrumbs.map((crumb, index) => (
          <span key={crumb.path} className="flex items-center gap-1">
            {index > 0 && <ChevronRight className="h-3 w-3" />}
            {index < breadcrumbs.length - 1 ? (
              <a href={crumb.path} className="hover:text-foreground transition-colors">
                {crumb.label}
              </a>
            ) : (
              <span className="text-foreground font-medium">{crumb.label}</span>
            )}
          </span>
        ))}
      </nav>
      <div className="ml-auto">
        <h1 className="text-lg font-semibold">{getTitle()}</h1>
      </div>
    </header>
  );
}