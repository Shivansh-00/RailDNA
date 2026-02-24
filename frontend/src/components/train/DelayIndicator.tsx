'use client';

import type { DelayPrediction } from '@/lib/api';

interface DelayIndicatorProps {
  prediction: DelayPrediction;
}

function getRiskColor(risk: string) {
  switch (risk) {
    case 'low': return { text: 'text-positive', bg: 'bg-positive/15', border: 'border-positive/30', label: 'Low Risk' };
    case 'medium': return { text: 'text-yellow-400', bg: 'bg-yellow-400/15', border: 'border-yellow-400/30', label: 'Medium Risk' };
    case 'high': return { text: 'text-risk', bg: 'bg-risk/15', border: 'border-risk/30', label: 'High Risk' };
    default: return { text: 'text-secondary', bg: 'bg-white/5', border: 'border-white/10', label: 'Unknown' };
  }
}

const factorLabels: Record<string, string> = {
  fog_season: '🌫️ Fog Season',
  monsoon_impact: '🌧️ Monsoon Impact',
  section_congestion: '🚉 Section Congestion',
  maintenance_block: '🔧 Maintenance Block',
  festival_rush: '🎊 Festival Rush',
  signal_failure: '🚦 Signal Issue',
  crew_change_delay: '👷 Crew Change',
  track_condition: '🛤️ Track Condition',
};

export function DelayIndicator({ prediction }: DelayIndicatorProps) {
  const risk = getRiskColor(prediction.risk_level);

  return (
    <div className="surface p-5">
      <h3 className="text-base font-semibold">Delay Prediction</h3>
      <p className="mt-1 text-xs text-secondary">AI-powered delay forecast</p>

      <div className="mt-4 flex items-center gap-4">
        {/* Delay Value */}
        <div className={`rounded-xl border ${risk.border} ${risk.bg} px-4 py-3 text-center`}>
          <p className={`text-3xl font-bold ${risk.text}`}>{prediction.predicted_delay_minutes}</p>
          <p className="text-xs text-secondary">min predicted</p>
        </div>

        {/* Confidence & Risk */}
        <div className="flex-1 space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-sm text-secondary">Confidence</span>
            <span className="text-sm font-medium">{Math.round(prediction.confidence * 100)}%</span>
          </div>
          <div className="h-2 rounded-full bg-white/10">
            <div
              className="h-full rounded-full bg-accent transition-all"
              style={{ width: `${prediction.confidence * 100}%` }}
            />
          </div>
          <div className="flex items-center gap-2">
            <div className={`h-2 w-2 rounded-full ${risk.bg}`} />
            <span className={`text-xs font-medium ${risk.text}`}>{risk.label}</span>
          </div>
        </div>
      </div>

      {/* Contributing Factors */}
      {prediction.factors.length > 0 && (
        <div className="mt-4">
          <p className="text-xs text-secondary mb-2">Contributing Factors</p>
          <div className="flex flex-wrap gap-2">
            {prediction.factors.map((f) => (
              <span key={f} className="rounded-lg bg-white/5 border border-white/10 px-2 py-1 text-xs">
                {factorLabels[f] || f}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Historical Average */}
      <div className="mt-3 text-xs text-secondary">
        Historical avg: <span className="text-white">{prediction.historical_avg_delay} min</span>
      </div>
    </div>
  );
}
