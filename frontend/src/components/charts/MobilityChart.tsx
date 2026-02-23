'use client';

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { mobilityTrend } from '@/lib/mock-data';

export function MobilityChart() {
  return (
    <div className="surface p-5">
      <h3 className="text-base font-semibold">Economic Mobility Trajectory</h3>
      <div className="mt-4 h-72">
        <ResponsiveContainer>
          <LineChart data={mobilityTrend}>
            <CartesianGrid stroke="#2b3444" strokeDasharray="3 3" />
            <XAxis dataKey="month" stroke="#9CA3AF" />
            <YAxis stroke="#9CA3AF" />
            <Tooltip contentStyle={{ backgroundColor: '#111827', border: '1px solid #243042' }} />
            <Line type="monotone" dataKey="sleeper" stroke="#64748b" strokeWidth={2} />
            <Line type="monotone" dataKey="ac3" stroke="#3B82F6" strokeWidth={2} />
            <Line type="monotone" dataKey="ac2" stroke="#22C55E" strokeWidth={2} />
            <Line type="monotone" dataKey="ac1" stroke="#f59e0b" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
