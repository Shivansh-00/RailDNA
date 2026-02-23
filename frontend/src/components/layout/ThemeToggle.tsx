'use client';

import { useEffect, useState } from 'react';

export function ThemeToggle() {
  const [theme, setTheme] = useState<'dark' | 'light'>('dark');

  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark');
  }, [theme]);

  return (
    <button
      aria-label="Toggle theme"
      className="rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm text-secondary hover:text-white"
      onClick={() => setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'))}
    >
      {theme === 'dark' ? 'Dark' : 'Light'}
    </button>
  );
}
