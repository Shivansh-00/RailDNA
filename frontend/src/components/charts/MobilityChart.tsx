'use client';

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { mobilityTrend } from '@/lib/mock-data';

export function MobilityChart() {
  return (
    <div className="surface p-5">
      <h3 className="text-base font-semibold">On-Time Performance Trend</h3>
      <div className="mt-4 h-72">
        <ResponsiveContainer>
          <LineChart data={mobilityTrend}>
            <CartesianGrid stroke="#2b3444" strokeDasharray="3 3" />
            <XAxis dataKey="month" stroke="#9CA3AF" />
            <YAxis stroke="#9CA3AF" />
            <Tooltip contentStyle={{ backgroundColor: '#111827', border: '1px solid #243042' }} />
            <Line type="monotone" dataKey="onTime" stroke="#22C55E" strokeWidth={2} name="On Time %" />
            <Line type="monotone" dataKey="delayed" stroke="#F59E0B" strokeWidth={2} name="Delayed %" />
            <Line type="monotone" dataKey="late" stroke="#EF4444" strokeWidth={2} name="Late %" />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
