'use client';

import Map, { Marker } from 'react-map-gl';

const cities = [
  { name: 'Delhi', lat: 28.6139, lon: 77.209 },
  { name: 'Mumbai', lat: 19.076, lon: 72.8777 },
  { name: 'Patna', lat: 25.5941, lon: 85.1376 },
  { name: 'Bengaluru', lat: 12.9716, lon: 77.5946 }
];

export function MigrationMap() {
  const token = process.env.NEXT_PUBLIC_MAPBOX_TOKEN;

  if (!token) {
    return (
      <div className="surface flex h-[440px] items-center justify-center p-5 text-secondary">
        Mapbox token missing. Set NEXT_PUBLIC_MAPBOX_TOKEN for animated corridor rendering.
      </div>
    );
  }

  return (
    <div className="surface h-[440px] overflow-hidden">
      <Map
        mapboxAccessToken={token}
        initialViewState={{ longitude: 78.9, latitude: 22.5, zoom: 3.6 }}
        mapStyle="mapbox://styles/mapbox/dark-v11"
      >
        {cities.map((city) => (
          <Marker key={city.name} longitude={city.lon} latitude={city.lat}>
            <div className="h-3 w-3 rounded-full bg-accent shadow-[0_0_20px_rgba(59,130,246,.9)]" />
          </Marker>
        ))}
      </Map>
    </div>
  );
}
