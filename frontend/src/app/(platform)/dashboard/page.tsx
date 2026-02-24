'use client';

import { TrainSearch } from '@/components/train/TrainSearch';
import { MobilityChart } from '@/components/charts/MobilityChart';
import { RadarChartCard } from '@/components/charts/RadarChartCard';
import { useLiveTrains } from '@/lib/api';
import { TrainStatusCard } from '@/components/train/TrainStatusCard';
import { useRouter } from 'next/navigation';

export default function DashboardPage() {
  const { trains } = useLiveTrains();
  const router = useRouter();

  const onTime = trains.filter((t) => t.delay_minutes <= 0).length;
  const delayed = trains.filter((t) => t.delay_minutes > 0).length;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-sm text-secondary mt-1">Overview of Indian Railways tracking</p>
      </div>

      {/* Stats Summary */}
      <section className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="surface p-4 text-center">
          <p className="text-2xl font-bold">{trains.length}</p>
          <p className="text-xs text-secondary mt-1">Tracking</p>
        </div>
        <div className="surface p-4 text-center">
          <p className="text-2xl font-bold text-positive">{onTime}</p>
          <p className="text-xs text-secondary mt-1">On Time</p>
        </div>
        <div className="surface p-4 text-center">
          <p className="text-2xl font-bold text-risk">{delayed}</p>
          <p className="text-xs text-secondary mt-1">Delayed</p>
        </div>
        <div className="surface p-4 text-center">
          <p className="text-2xl font-bold text-accent">{trains.length > 0 ? Math.round((onTime / trains.length) * 100) : 0}%</p>
          <p className="text-xs text-secondary mt-1">Punctuality</p>
        </div>
      </section>

      <section className="grid-analytics">
        <div className="xl:col-span-4">
          <TrainSearch />
          {/* Recent trains */}
          <div className="mt-4 space-y-2">
            {trains.slice(0, 4).map((t) => (
              <TrainStatusCard key={t.train_number} train={t} compact onClick={() => router.push(`/train/${t.train_number}`)} />
            ))}
          </div>
        </div>
        <div className="xl:col-span-8"><MobilityChart /></div>
      </section>

      <section className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        <RadarChartCard />
      </section>
    </div>
  );
}
