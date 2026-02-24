'use client';

import { useParams, useRouter } from 'next/navigation';
import { useTrainDetail, useTrainWebSocket } from '@/lib/api';
import { TrainStatusCard } from '@/components/train/TrainStatusCard';
import { RouteTimeline } from '@/components/train/RouteTimeline';
import { DelayIndicator } from '@/components/train/DelayIndicator';
import { LiveTrainMap } from '@/components/train/LiveTrainMap';
import { LoaderSkeleton } from '@/components/ui/LoaderSkeleton';
import { ErrorFallback } from '@/components/states/ErrorFallback';

export default function TrainDetailPage() {
  const params = useParams();
  const router = useRouter();
  const trainNumber = params.trainNumber as string;

  const { detail, loading, error, refresh } = useTrainDetail(trainNumber);
  const { status: wsStatus, connected: wsConnected } = useTrainWebSocket(trainNumber);

  // Prefer WebSocket data if available, otherwise use REST
  const currentStatus = wsStatus || detail?.status;

  if (loading && !detail) {
    return (
      <div className="space-y-4">
        <LoaderSkeleton />
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <LoaderSkeleton />
          <LoaderSkeleton />
        </div>
      </div>
    );
  }

  if (error && !detail) {
    return <ErrorFallback message={error || `Could not load data for train ${trainNumber}`} />;
  }

  const provider = currentStatus?.source_provider || 'unknown';
  const isRealData = provider === 'irctc' || provider === 'ntes';

  return (
    <div className="space-y-5">
      {/* Header Row */}
      <div className="flex flex-wrap items-center gap-3">
        <button
          onClick={() => router.push('/live')}
          className="rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-secondary hover:text-white transition"
        >
          ← Back
        </button>

        <div className="flex-1 min-w-0">
          <h1 className="text-xl font-bold truncate">
            🚆 {currentStatus?.train_name || `Train ${trainNumber}`}
          </h1>
          <p className="text-sm text-secondary">Train #{trainNumber}</p>
        </div>

        <div className="flex items-center gap-2 flex-shrink-0">
          {/* Data source badge */}
          <span className={`rounded-lg border px-2.5 py-1 text-[11px] font-medium ${
            isRealData
              ? 'border-accent/30 bg-accent/10 text-accent'
              : 'border-white/10 bg-white/5 text-secondary'
          }`}>
            {provider === 'irctc' ? '📡 IRCTC Live' : provider === 'ntes' ? '📡 NTES' : '🔄 Simulated'}
          </span>

          {/* WebSocket indicator */}
          <span className={`flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[11px] ${
            wsConnected
              ? 'border-positive/30 bg-positive/10 text-positive'
              : 'border-yellow-400/30 bg-yellow-400/10 text-yellow-400'
          }`}>
            <span className={`h-1.5 w-1.5 rounded-full ${wsConnected ? 'animate-pulse bg-positive' : 'bg-yellow-400'}`} />
            {wsConnected ? 'Live' : 'Polling'}
          </span>

          {/* Refresh */}
          <button
            onClick={refresh}
            className="rounded-lg border border-white/10 bg-white/5 px-3 py-1 text-sm text-secondary hover:text-white transition"
            title="Refresh now"
          >
            ↻
          </button>
        </div>
      </div>

      {/* Current Status Banner */}
      {currentStatus && (
        <div className={`surface p-4 flex flex-wrap items-center gap-6 ${
          currentStatus.delay_minutes <= 0
            ? 'border-positive/20'
            : currentStatus.delay_minutes <= 15
              ? 'border-yellow-400/20'
              : 'border-risk/20'
        }`}>
          <div className="flex items-center gap-3">
            <div className={`text-4xl`}>
              {currentStatus.delay_minutes <= 0 ? '✅' : currentStatus.delay_minutes <= 15 ? '⏳' : '⚠️'}
            </div>
            <div>
              <p className="text-lg font-bold">
                {currentStatus.delay_minutes <= 0
                  ? 'On Time'
                  : `Delayed by ${currentStatus.delay_minutes} min`}
              </p>
              <p className="text-sm text-secondary">{currentStatus.status}</p>
            </div>
          </div>
          <div className="h-10 w-px bg-white/10 hidden sm:block" />
          <div>
            <p className="text-xs text-secondary">Current Location</p>
            <p className="text-sm font-medium">📍 {currentStatus.current_station}</p>
          </div>
          {currentStatus.speed_kmph && currentStatus.speed_kmph > 0 && (
            <>
              <div className="h-10 w-px bg-white/10 hidden sm:block" />
              <div>
                <p className="text-xs text-secondary">Speed</p>
                <p className="text-sm font-medium">🚄 {Math.round(currentStatus.speed_kmph)} km/h</p>
              </div>
            </>
          )}
        </div>
      )}

      {/* Map + Delay Prediction */}
      <section className="grid grid-cols-1 gap-4 xl:grid-cols-12">
        <div className="xl:col-span-8">
          {currentStatus && (
            <LiveTrainMap
              trains={[currentStatus]}
              selectedTrain={trainNumber}
            />
          )}
        </div>
        <div className="xl:col-span-4 space-y-4">
          {detail?.delay_prediction && <DelayIndicator prediction={detail.delay_prediction} />}
          {currentStatus && <TrainStatusCard train={currentStatus} />}
        </div>
      </section>

      {/* Route Timeline */}
      {detail && detail.route.length > 0 && (
        <section>
          <RouteTimeline route={detail.route} />
        </section>
      )}
    </div>
  );
}
