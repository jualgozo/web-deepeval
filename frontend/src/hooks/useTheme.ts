import { useEffect } from 'react';

type Theme = 'light' | 'dark';

export function useTheme() {
  const getStoredTheme = (): Theme => {
    const stored = localStorage.getItem('theme');
    if (stored === 'light' || stored === 'dark') return stored;
    return 'dark';
  };

  const theme = getStoredTheme();

  useEffect(() => {
    const root = document.documentElement;
    root.classList.remove('light', 'dark');
    root.classList.add(theme);
    localStorage.setItem('theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    const current = localStorage.getItem('theme') as Theme || 'dark';
    const next = current === 'dark' ? 'light' : 'dark';
    const root = document.documentElement;
    root.classList.remove('light', 'dark');
    root.classList.add(next);
    localStorage.setItem('theme', next);
    window.location.reload();
  };

  return { theme, toggleTheme };
}