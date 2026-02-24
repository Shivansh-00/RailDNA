'use client';

import { motion } from 'framer-motion';
import type { TrainStatus } from '@/lib/api';

interface TrainStatusCardProps {
  train: TrainStatus;
  onClick?: () => void;
  compact?: boolean;
}

function getDelayColor(delay: number): string {
  if (delay <= 0) return 'text-positive';
  if (delay <= 15) return 'text-yellow-400';
  if (delay <= 30) return 'text-orange-400';
  return 'text-risk';
}

function getDelayBg(delay: number): string {
  if (delay <= 0) return 'bg-positive/10 border-positive/30';
  if (delay <= 15) return 'bg-yellow-400/10 border-yellow-400/30';
  if (delay <= 30) return 'bg-orange-400/10 border-orange-400/30';
  return 'bg-risk/10 border-risk/30';
}

function getStatusIcon(status: string): string {
  switch (status) {
    case 'On Time': return '✅';
    case 'Running Late': return '⏳';
    case 'Arrived': return '🏁';
    case 'Departed': return '🚆';
    case 'Yet to Depart': return '⏸️';
    default: return '🔵';
  }
}

export function TrainStatusCard({ train, onClick, compact = false }: TrainStatusCardProps) {
  return (
    <motion.div
      className={`surface cursor-pointer transition-all hover:bg-white/5 ${compact ? 'p-3' : 'p-5'}`}
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -2 }}
      onClick={onClick}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-2">
            <span className="text-sm">{getStatusIcon(train.status)}</span>
            <h3 className={`font-semibold ${compact ? 'text-sm' : 'text-base'}`}>{train.train_name}</h3>
          </div>
          <p className="mt-1 text-xs text-secondary">{train.train_number}</p>
        </div>
        <div className={`rounded-lg border px-2.5 py-1 ${getDelayBg(train.delay_minutes)}`}>
          <span className={`text-sm font-semibold ${getDelayColor(train.delay_minutes)}`}>
            {train.delay_minutes <= 0 ? 'On Time' : `+${train.delay_minutes}m`}
          </span>
        </div>
      </div>

      {!compact && (
        <>
          <div className="mt-3 flex items-center gap-4 text-sm text-secondary">
            <span>📍 {train.current_station}</span>
            {train.speed_kmph && train.speed_kmph > 0 && (
              <span>🚄 {Math.round(train.speed_kmph)} km/h</span>
            )}
          </div>
          <div className="mt-2 flex items-center justify-between text-xs text-secondary">
            <span>{train.status}</span>
            <span className="text-[10px] opacity-60">via {train.source_provider}</span>
          </div>
        </>
      )}
    </motion.div>
  );
}
