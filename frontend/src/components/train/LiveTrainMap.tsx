'use client';

import { useEffect, useState } from 'react';
import Map, { Marker, Popup } from 'react-map-gl';
import type { TrainStatus } from '@/lib/api';

interface LiveTrainMapProps {
  trains: TrainStatus[];
  onSelectTrain?: (trainNumber: string) => void;
  selectedTrain?: string | null;
}

function getDelayColor(delay: number): string {
  if (delay <= 0) return '#22C55E';     // green – on time
  if (delay <= 15) return '#F59E0B';    // amber – slightly late
  if (delay <= 30) return '#F97316';    // orange – late
  return '#EF4444';                     // red – very late
}

function getDelayLabel(delay: number): string {
  if (delay <= 0) return 'On Time';
  return `+${delay} min`;
}

export function LiveTrainMap({ trains, onSelectTrain, selectedTrain }: LiveTrainMapProps) {
  const [popupTrain, setPopupTrain] = useState<TrainStatus | null>(null);
  const token = process.env.NEXT_PUBLIC_MAPBOX_TOKEN;

  // Filter trains with valid coordinates
  const mappableTrains = trains.filter((t) => t.lat && t.lng);

  if (!token) {
    return (
      <div className="surface flex h-[500px] flex-col items-center justify-center gap-3 p-5">
        <div className="text-4xl">🗺️</div>
        <p className="text-secondary text-sm">Set <code className="text-accent">NEXT_PUBLIC_MAPBOX_TOKEN</code> for live map visualization</p>
        <div className="mt-4 grid w-full max-w-2xl grid-cols-1 gap-2 sm:grid-cols-2">
          {trains.slice(0, 6).map((t) => (
            <button
              key={t.train_number}
              onClick={() => onSelectTrain?.(t.train_number)}
              className="surface flex items-center gap-3 p-3 text-left transition hover:bg-white/5"
            >
              <div className="h-3 w-3 rounded-full" style={{ backgroundColor: getDelayColor(t.delay_minutes) }} />
              <div>
                <p className="text-sm font-medium">{t.train_name}</p>
                <p className="text-xs text-secondary">{t.train_number} · {getDelayLabel(t.delay_minutes)}</p>
              </div>
            </button>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="surface h-[500px] overflow-hidden">
      <Map
        mapboxAccessToken={token}
        initialViewState={{ longitude: 78.9, latitude: 22.5, zoom: 4.2 }}
        mapStyle="mapbox://styles/mapbox/dark-v11"
        style={{ width: '100%', height: '100%' }}
      >
        {mappableTrains.map((train) => (
          <Marker
            key={train.train_number}
            longitude={train.lng!}
            latitude={train.lat!}
            anchor="center"
            onClick={(e) => {
              e.originalEvent.stopPropagation();
              setPopupTrain(train);
              onSelectTrain?.(train.train_number);
            }}
          >
            <div
              className={`relative cursor-pointer transition-transform ${selectedTrain === train.train_number ? 'scale-150' : 'hover:scale-125'}`}
              title={`${train.train_name} (${train.train_number})`}
            >
              <div
                className="h-4 w-4 rounded-full border-2 border-white/40"
                style={{
                  backgroundColor: getDelayColor(train.delay_minutes),
                  boxShadow: `0 0 12px ${getDelayColor(train.delay_minutes)}`,
                }}
              />
              {train.speed_kmph && train.speed_kmph > 0 && (
                <div className="absolute -top-5 left-1/2 -translate-x-1/2 whitespace-nowrap rounded bg-black/80 px-1.5 py-0.5 text-[10px] text-white">
                  {Math.round(train.speed_kmph)} km/h
                </div>
              )}
            </div>
          </Marker>
        ))}

        {popupTrain && popupTrain.lat && popupTrain.lng && (
          <Popup
            longitude={popupTrain.lng}
            latitude={popupTrain.lat}
            anchor="bottom"
            onClose={() => setPopupTrain(null)}
            closeOnClick={false}
          >
            <div className="min-w-[180px] p-1">
              <p className="font-semibold text-gray-900">{popupTrain.train_name}</p>
              <p className="text-xs text-gray-600">{popupTrain.train_number}</p>
              <div className="mt-1 flex items-center gap-2">
                <div
                  className="h-2 w-2 rounded-full"
                  style={{ backgroundColor: getDelayColor(popupTrain.delay_minutes) }}
                />
                <span className="text-xs">{popupTrain.status} · {getDelayLabel(popupTrain.delay_minutes)}</span>
              </div>
              <p className="mt-1 text-xs text-gray-500">Near {popupTrain.current_station}</p>
              {popupTrain.speed_kmph && (
                <p className="text-xs text-gray-500">{Math.round(popupTrain.speed_kmph)} km/h</p>
              )}
            </div>
          </Popup>
        )}
      </Map>
    </div>
  );
}
