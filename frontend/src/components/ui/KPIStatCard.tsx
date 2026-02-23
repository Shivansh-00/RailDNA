'use client';

import { motion } from 'framer-motion';
import { AnimatedNumber } from './AnimatedNumber';

interface KPIStatCardProps {
  label: string;
  value: number;
  delta: number;
}

export function KPIStatCard({ label, value, delta }: KPIStatCardProps) {
  const isUp = delta >= 0;

  return (
    <motion.div
      className="surface p-5"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      whileHover={{ y: -3 }}
    >
      <p className="text-sm text-secondary">{label}</p>
      <p className="mt-3 text-3xl font-semibold tracking-tight"><AnimatedNumber value={value} decimals={value % 1 ? 1 : 0} /></p>
      <p className={`mt-2 text-sm ${isUp ? 'text-positive' : 'text-risk'}`}>{isUp ? '▲' : '▼'} {Math.abs(delta)}%</p>
    </motion.div>
  );
}
