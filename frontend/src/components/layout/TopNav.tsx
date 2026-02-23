import { ThemeToggle } from './ThemeToggle';

export function TopNav() {
  return (
    <header className="sticky top-0 z-10 flex h-16 items-center justify-between border-b border-white/10 bg-bg/90 px-6 backdrop-blur">
      <div>
        <p className="text-sm text-secondary">National Railway Behavioral Intelligence Grid</p>
      </div>
      <div className="flex items-center gap-3">
        <button className="rounded-lg border border-white/10 px-3 py-2 text-sm text-secondary hover:text-white">Export Briefing</button>
        <ThemeToggle />
      </div>
    </header>
  );
}
