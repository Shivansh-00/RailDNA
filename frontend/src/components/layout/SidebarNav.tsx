'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

const items = [
  { href: '/live', label: '🚆 Track Trains', desc: 'Live status & map' },
  { href: '/dashboard', label: '📊 Dashboard', desc: 'Overview & analytics' },
  { href: '/economic', label: '📈 Analytics', desc: 'Performance trends' },
];

export function SidebarNav() {
  const pathname = usePathname();

  return (
    <aside className="hidden w-72 shrink-0 border-r border-white/10 bg-black/20 p-6 lg:block">
      <Link href="/" className="block">
        <div className="flex items-center gap-2">
          <span className="text-xl">🚆</span>
          <div>
            <h1 className="text-lg font-bold">Where is My Train</h1>
            <p className="text-[10px] uppercase tracking-widest text-secondary">Live Tracking</p>
          </div>
        </div>
      </Link>
      <nav className="mt-10 space-y-1" aria-label="Primary">
        {items.map((item) => {
          const active = pathname === item.href || pathname.startsWith(item.href + '/');
          return (
            <Link key={item.href} href={item.href} className={`block rounded-xl px-4 py-3 transition ${active ? 'bg-accent/15 text-accent' : 'text-secondary hover:bg-white/5 hover:text-white'}`}>
              <span className="text-sm font-medium">{item.label}</span>
              <p className="text-[11px] text-secondary mt-0.5">{item.desc}</p>
            </Link>
          );
        })}
      </nav>

      <div className="mt-auto pt-8 border-t border-white/5 mt-8">
        <p className="text-[10px] text-secondary">Powered by Indian Railways Data</p>
      </div>
    </aside>
  );
}
