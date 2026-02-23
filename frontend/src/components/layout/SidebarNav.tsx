'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

const items = [
  { href: '/dashboard', label: 'Command Center' },
  { href: '/migration', label: 'Migration Intelligence' },
  { href: '/economic', label: 'Economic Mobility' }
];

export function SidebarNav() {
  const pathname = usePathname();

  return (
    <aside className="hidden w-72 shrink-0 border-r border-white/10 bg-black/20 p-6 lg:block">
      <p className="text-xs uppercase tracking-[0.2em] text-secondary">RailDNA</p>
      <h1 className="mt-2 text-2xl font-semibold">Mobility Intelligence</h1>
      <nav className="mt-10 space-y-2" aria-label="Primary">
        {items.map((item) => {
          const active = pathname === item.href;
          return (
            <Link key={item.href} href={item.href} className={`block rounded-xl px-4 py-3 text-sm transition ${active ? 'bg-accent/15 text-accent' : 'text-secondary hover:bg-white/5 hover:text-white'}`}>
              {item.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
