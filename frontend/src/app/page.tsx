import Link from 'next/link';
import { kpis } from '@/lib/mock-data';
import { KPIStatCard } from '@/components/ui/KPIStatCard';

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-hero-glow">
      <section className="mx-auto max-w-6xl px-6 py-24">
        <p className="text-sm uppercase tracking-[0.2em] text-accent">RailDNA</p>
        <h1 className="mt-6 max-w-4xl text-5xl font-semibold leading-tight md:text-6xl">AI-Powered Mobility Intelligence for the World&apos;s Largest Railway Network</h1>
        <p className="mt-6 max-w-3xl text-lg text-secondary">Model traveler behavior as genomic mobility signatures, detect socioeconomic class shifts, and monitor national migration corridors with explainable AI.</p>
        <div className="mt-10 flex flex-wrap gap-3">
          <Link href="/dashboard" className="rounded-xl bg-accent px-5 py-3 text-sm font-medium text-white">Open Command Center</Link>
          <Link href="/migration" className="rounded-xl border border-white/20 px-5 py-3 text-sm text-secondary hover:text-white">Explore Migration Graph</Link>
        </div>
      </section>
      <section className="mx-auto max-w-6xl px-6 pb-16">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          {kpis.map((kpi) => <KPIStatCard key={kpi.label} {...kpi} />)}
        </div>
      </section>
    </main>
  );
}
