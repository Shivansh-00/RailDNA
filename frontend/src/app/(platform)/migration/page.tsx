import { MigrationMap } from '@/components/migration/MigrationMap';
import { KPIStatCard } from '@/components/ui/KPIStatCard';

export default function MigrationPage() {
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <KPIStatCard label="Hub Centrality Peak" value={0.91} delta={4.6} />
        <KPIStatCard label="Community Clusters" value={12} delta={9.1} />
        <KPIStatCard label="Flow Shift Alerts" value={5} delta={-12.0} />
      </div>
      <MigrationMap />
    </div>
  );
}
