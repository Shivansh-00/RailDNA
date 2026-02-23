import { GenomeCard } from '@/components/genome/GenomeCard';
import { MobilityChart } from '@/components/charts/MobilityChart';
import { RadarChartCard } from '@/components/charts/RadarChartCard';
import { MigrationMap } from '@/components/migration/MigrationMap';
import { KPIStatCard } from '@/components/ui/KPIStatCard';
import { kpis } from '@/lib/mock-data';

export default function DashboardPage() {
  return (
    <div className="space-y-5">
      <section className="grid grid-cols-1 gap-4 xl:grid-cols-4">
        {kpis.map((kpi) => <KPIStatCard key={kpi.label} {...kpi} />)}
      </section>

      <section className="grid-analytics">
        <div className="xl:col-span-4"><GenomeCard archetype="Class-Upgrader" mobilityScore={78.4} trend="up" /></div>
        <div className="xl:col-span-8"><MigrationMap /></div>
      </section>

      <section className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        <MobilityChart />
        <RadarChartCard />
      </section>
    </div>
  );
}
