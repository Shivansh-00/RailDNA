'use client';

import { motion } from 'framer-motion';

interface GenomeCardProps {
  archetype: string;
  mobilityScore: number;
  trend: 'up' | 'down';
}

export function GenomeCard({ archetype, mobilityScore, trend }: GenomeCardProps) {
  const stroke = trend === 'up' ? '#22C55E' : '#EF4444';
  const normalized = Math.min(100, Math.max(0, mobilityScore));
  const dash = `${normalized * 2.64} 264`;

  return (
    <motion.section className="surface p-6" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <h3 className="text-base font-semibold">Travel Genome</h3>
      <p className="mt-1 text-sm text-secondary">Archetype: {archetype}</p>
      <div className="mt-5 flex items-center gap-4">
        <svg width="100" height="100" viewBox="0 0 100 100" role="img" aria-label="Mobility score ring">
          <circle cx="50" cy="50" r="42" fill="none" stroke="#1f2a3d" strokeWidth="8" />
          <circle cx="50" cy="50" r="42" fill="none" stroke={stroke} strokeWidth="8" strokeDasharray={dash} strokeLinecap="round" transform="rotate(-90 50 50)" />
        </svg>
        <div>
          <p className="text-3xl font-semibold">{mobilityScore.toFixed(1)}</p>
          <p className={`text-sm ${trend === 'up' ? 'text-positive' : 'text-risk'}`}>{trend === 'up' ? 'Upward mobility signal' : 'Downward mobility signal'}</p>
        </div>
      </div>
    </motion.section>
  );
}
