import Link from 'next/link';
import { ThemeToggle } from './ThemeToggle';

export function TopNav() {
  return (
    <header className="sticky top-0 z-10 flex h-16 items-center justify-between border-b border-white/10 bg-bg/90 px-6 backdrop-blur">
      <div className="flex items-center gap-3 lg:hidden">
        <Link href="/" className="flex items-center gap-2">
          <span className="text-lg">🚆</span>
          <span className="font-bold">Where is My Train</span>
        </Link>
      </div>
      <div className="hidden lg:block">
        <p className="text-sm text-secondary">Live Indian Railways Tracking</p>
      </div>
      <div className="flex items-center gap-3">
        <span className="flex items-center gap-1.5 rounded-lg border border-positive/30 bg-positive/10 px-2 py-1 text-xs text-positive">
          <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-positive" />
          Live
        </span>
        <ThemeToggle />
      </div>
    </header>
  );
}
