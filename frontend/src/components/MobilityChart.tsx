'use client';

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const data = Array.from({ length: 12 }).map((_, i) => ({ month: `M${i + 1}`, score: 1.5 + Math.sin(i / 2) * 0.8 + i * 0.08 }));

export function MobilityChart() {
  return (
    <div style={{ width: '100%', height: 280 }}>
      <ResponsiveContainer>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#33415c" />
          <XAxis dataKey="month" stroke="#8c97b5" />
          <YAxis stroke="#8c97b5" />
          <Tooltip />
          <Line type="monotone" dataKey="score" stroke="#4f7cff" strokeWidth={3} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
