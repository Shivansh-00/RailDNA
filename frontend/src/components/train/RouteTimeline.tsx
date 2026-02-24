'use client';

import type { StationStop } from '@/lib/api';

interface RouteTimelineProps {
  route: StationStop[];
}

function getStopColor(delay: number): string {
  if (delay <= 0) return 'bg-positive';
  if (delay <= 10) return 'bg-yellow-400';
  if (delay <= 20) return 'bg-orange-400';
  return 'bg-risk';
}

export function RouteTimeline({ route }: RouteTimelineProps) {
  if (route.length === 0) return null;

  return (
    <div className="surface p-5">
      <h3 className="text-base font-semibold">Route Timeline</h3>
      <p className="mt-1 text-xs text-secondary">{route.length} stops · {route[route.length - 1].distance_km} km</p>

      <div className="mt-4 space-y-0">
        {route.map((stop, i) => {
          const isFirst = i === 0;
          const isLast = i === route.length - 1;
          return (
            <div key={stop.station_code} className="flex gap-3">
              {/* Timeline line */}
              <div className="flex flex-col items-center">
                <div className={`h-3 w-3 rounded-full ${getStopColor(stop.delay_minutes)} ring-2 ring-white/10`} />
                {!isLast && <div className="w-0.5 flex-1 bg-white/10" />}
              </div>

              {/* Stop info */}
              <div className={`flex-1 pb-4 ${isLast ? 'pb-0' : ''}`}>
                <div className="flex items-baseline justify-between">
                  <div>
                    <span className="text-sm font-medium">{stop.station_name}</span>
                    <span className="ml-2 text-xs text-secondary">{stop.station_code}</span>
                  </div>
                  {stop.delay_minutes > 0 && (
                    <span className="text-xs font-medium text-risk">+{stop.delay_minutes}m</span>
                  )}
                </div>

                <div className="mt-0.5 flex items-center gap-3 text-xs text-secondary">
                  {stop.scheduled_arrival && (
                    <span>
                      Arr: <span className="text-white">{stop.scheduled_arrival}</span>
                      {stop.actual_arrival && stop.actual_arrival !== stop.scheduled_arrival && (
                        <span className="ml-1 text-yellow-400">({stop.actual_arrival})</span>
                      )}
                    </span>
                  )}
                  {stop.scheduled_departure && (
                    <span>
                      Dep: <span className="text-white">{stop.scheduled_departure}</span>
                      {stop.actual_departure && stop.actual_departure !== stop.scheduled_departure && (
                        <span className="ml-1 text-yellow-400">({stop.actual_departure})</span>
                      )}
                    </span>
                  )}
                  {stop.platform && <span>Pf: {stop.platform}</span>}
                </div>

                {!isFirst && (
                  <p className="mt-0.5 text-[10px] text-secondary opacity-60">{stop.distance_km} km from origin</p>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
