'use client';

import { useState } from 'react';
import { useLiveTrains } from '@/lib/api';
import { LiveTrainMap } from '@/components/train/LiveTrainMap';
import { TrainStatusCard } from '@/components/train/TrainStatusCard';
import { TrainSearch } from '@/components/train/TrainSearch';
import { LoaderSkeleton } from '@/components/ui/LoaderSkeleton';
import { useRouter } from 'next/navigation';

export default function LivePage() {
  const { trains, loading, error, refresh } = useLiveTrains();
  const [selectedTrain, setSelectedTrain] = useState<string | null>(null);
  const router = useRouter();

  const onTime = trains.filter((t) => t.delay_minutes <= 0).length;
  const delayed = trains.filter((t) => t.delay_minutes > 0).length;
  const avgDelay = trains.length > 0
    ? Math.round(trains.reduce((sum, t) => sum + t.delay_minutes, 0) / trains.length)
    : 0;

  const handleTrainClick = (trainNumber: string) => {
    setSelectedTrain(trainNumber);
    router.push(`/train/${trainNumber}`);
  };

  return (
    <div className="space-y-5">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Where is My Train?</h1>
          <p className="text-sm text-secondary mt-1">Track any Indian Railway train in real-time</p>
        </div>
        <button
          onClick={refresh}
          className="rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-secondary hover:text-white transition"
        >
          ↻ Refresh
        </button>
      </div>

      {/* Quick Stats */}
      <section className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="surface p-4 text-center">
          <p className="text-2xl font-bold">{trains.length}</p>
          <p className="text-xs text-secondary mt-1">Trains Tracked</p>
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
          <p className="text-2xl font-bold text-yellow-400">{avgDelay}m</p>
          <p className="text-xs text-secondary mt-1">Avg Delay</p>
        </div>
      </section>

      {/* Search + Train List + Map */}
      <section className="grid grid-cols-1 gap-4 xl:grid-cols-12">
        <div className="xl:col-span-4 space-y-4">
          <TrainSearch />

          <div className="flex items-center justify-between px-1">
            <h3 className="text-sm font-semibold text-white">🔥 Popular Trains</h3>
            <span className="text-[10px] text-secondary">{trains.length} trains</span>
          </div>

          {loading && trains.length === 0 && (
            <div className="space-y-2">
              <LoaderSkeleton />
              <LoaderSkeleton />
              <LoaderSkeleton />
            </div>
          )}

          {error && <p className="text-sm text-risk">{error}</p>}

          <div className="space-y-2 max-h-[460px] overflow-y-auto pr-1">
            {trains.map((train) => (
              <TrainStatusCard
                key={train.train_number}
                train={train}
                compact
                onClick={() => handleTrainClick(train.train_number)}
              />
            ))}
          </div>
        </div>

        <div className="xl:col-span-8">
          <LiveTrainMap
            trains={trains}
            selectedTrain={selectedTrain}
            onSelectTrain={handleTrainClick}
          />
        </div>
      </section>
    </div>
  );
}
