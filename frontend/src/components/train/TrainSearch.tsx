'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';

export function TrainSearch() {
  const [trainNumber, setTrainNumber] = useState('');
  const [searching, setSearching] = useState(false);
  const router = useRouter();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const num = trainNumber.trim();
    if (!num) return;

    setSearching(true);
    router.push(`/train/${num}`);
    setTimeout(() => setSearching(false), 500);
  };

  const quickTrack = (num: string) => {
    setTrainNumber(num);
    router.push(`/train/${num}`);
  };

  const popularTrains = [
    { number: '12301', name: 'Howrah Rajdhani' },
    { number: '12951', name: 'Mumbai Rajdhani' },
    { number: '12627', name: 'Karnataka Exp' },
    { number: '12621', name: 'Tamil Nadu Exp' },
    { number: '12259', name: 'Duronto Exp' },
    { number: '22691', name: 'Bengaluru Rajdhani' },
  ];

  return (
    <div className="surface p-5">
      <h3 className="text-base font-bold flex items-center gap-2">
        <span>🔍</span> Where is My Train?
      </h3>
      <p className="mt-1 text-xs text-secondary">Enter any Indian Railway train number</p>
      <form onSubmit={handleSubmit} className="mt-3 flex gap-2">
        <input
          type="text"
          inputMode="numeric"
          value={trainNumber}
          onChange={(e) => setTrainNumber(e.target.value.replace(/\D/g, '').slice(0, 5))}
          placeholder="e.g. 12301"
          className="flex-1 rounded-xl border border-white/10 bg-white/5 px-4 py-2.5 text-sm text-white placeholder-secondary outline-none focus:border-accent focus:ring-1 focus:ring-accent"
          maxLength={5}
        />
        <button
          type="submit"
          disabled={!trainNumber.trim() || searching}
          className="rounded-xl bg-accent px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-accent/90 disabled:opacity-50"
        >
          {searching ? '...' : 'Track'}
        </button>
      </form>

      <div className="mt-3 flex flex-wrap gap-2">
        {popularTrains.map((t) => (
          <button
            key={t.number}
            type="button"
            onClick={() => quickTrack(t.number)}
            className="rounded-lg border border-white/10 bg-white/5 px-3 py-1.5 text-xs text-secondary transition hover:border-accent/30 hover:bg-accent/10 hover:text-white"
          >
            {t.number} · {t.name}
          </button>
        ))}
      </div>
    </div>
  );
}
