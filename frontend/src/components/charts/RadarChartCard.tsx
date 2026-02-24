'use client';

import { PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, RadarChart, ResponsiveContainer } from 'recharts';

const data = [
  { metric: 'Fog Impact', value: 78 },
  { metric: 'Congestion', value: 62 },
  { metric: 'Monsoon', value: 45 },
  { metric: 'Festival Rush', value: 55 },
  { metric: 'Track Quality', value: 71 }
];

export function RadarChartCard() {
  return (
    <div className="surface p-5">
      <h3 className="text-base font-semibold">Delay Factor Analysis</h3>
      <div className="mt-4 h-72">
        <ResponsiveContainer>
          <RadarChart outerRadius="75%" data={data}>
            <PolarGrid stroke="#243042" />
            <PolarAngleAxis dataKey="metric" tick={{ fill: '#9CA3AF', fontSize: 12 }} />
            <PolarRadiusAxis tick={false} axisLine={false} />
            <Radar dataKey="value" stroke="#3B82F6" fill="#3B82F6" fillOpacity={0.35} />
          </RadarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
