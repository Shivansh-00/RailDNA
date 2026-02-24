'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';

const popularTrains = [
  { number: '12301', name: 'Howrah Rajdhani', from: 'NDLS', to: 'HWH' },
  { number: '12951', name: 'Mumbai Rajdhani', from: 'MMCT', to: 'NDLS' },
  { number: '12627', name: 'Karnataka Express', from: 'NDLS', to: 'SBC' },
  { number: '12621', name: 'Tamil Nadu Express', from: 'NDLS', to: 'MAS' },
  { number: '12259', name: 'Sealdah Duronto', from: 'NDLS', to: 'SDAH' },
  { number: '22691', name: 'Bengaluru Rajdhani', from: 'NDLS', to: 'SBC' },
  { number: '12309', name: 'Rajdhani Express', from: 'NDLS', to: 'PNBE' },
  { number: '12723', name: 'Telangana Express', from: 'NDLS', to: 'SC' },
];

export default function LandingPage() {
  const [trainNumber, setTrainNumber] = useState('');
  const [searching, setSearching] = useState(false);
  const router = useRouter();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const num = trainNumber.trim();
    if (!num) return;
    setSearching(true);
    router.push(`/train/${num}`);
  };

  const quickTrack = (num: string) => {
    router.push(`/train/${num}`);
  };

  return (
    <main className="min-h-screen bg-hero-glow flex flex-col">
      {/* Header */}
      <header className="flex items-center justify-between px-6 py-4 md:px-12">
        <div className="flex items-center gap-2">
          <span className="text-2xl">🚆</span>
          <span className="text-lg font-bold">Where is My Train</span>
        </div>
        <Link href="/live" className="rounded-xl border border-white/20 px-4 py-2 text-sm text-secondary hover:text-white transition">
          Live Dashboard
        </Link>
      </header>

      {/* Hero Section */}
      <section className="flex-1 flex flex-col items-center justify-center px-6 pb-20">
        <div className="text-center max-w-3xl">
          <div className="inline-flex items-center gap-2 rounded-full border border-accent/30 bg-accent/10 px-4 py-1.5 text-xs text-accent mb-8">
            <span className="h-1.5 w-1.5 rounded-full bg-accent animate-pulse" />
            Real-time Indian Railways Tracking
          </div>

          <h1 className="text-5xl font-bold leading-tight md:text-7xl">
            Where is My
            <span className="text-accent"> Train</span>?
          </h1>

          <p className="mt-6 text-lg text-secondary max-w-xl mx-auto">
            Enter any train number to instantly see its live running status,
            current location, delay info, and complete route.
          </p>

          {/* Search Bar */}
          <form onSubmit={handleSubmit} className="mt-10 flex gap-3 max-w-lg mx-auto">
            <div className="relative flex-1">
              <span className="absolute left-4 top-1/2 -translate-y-1/2 text-secondary">🔍</span>
              <input
                type="text"
                inputMode="numeric"
                value={trainNumber}
                onChange={(e) => setTrainNumber(e.target.value.replace(/\D/g, '').slice(0, 5))}
                placeholder="Enter train number e.g. 12301"
                className="w-full rounded-2xl border border-white/15 bg-white/5 pl-11 pr-4 py-4 text-base text-white placeholder-secondary outline-none focus:border-accent focus:ring-2 focus:ring-accent/30 backdrop-blur-sm"
                maxLength={5}
                autoFocus
              />
            </div>
            <button
              type="submit"
              disabled={!trainNumber.trim() || searching}
              className="rounded-2xl bg-accent px-8 py-4 text-base font-semibold text-white transition hover:bg-accent/90 hover:shadow-lg hover:shadow-accent/25 disabled:opacity-50"
            >
              {searching ? 'Finding...' : 'Track'}
            </button>
          </form>

          {/* Popular Trains */}
          <div className="mt-8">
            <p className="text-xs text-secondary mb-3">Popular Trains</p>
            <div className="flex flex-wrap justify-center gap-2">
              {popularTrains.map((t) => (
                <button
                  key={t.number}
                  onClick={() => quickTrack(t.number)}
                  className="group rounded-xl border border-white/10 bg-white/5 px-3.5 py-2 text-xs transition hover:border-accent/30 hover:bg-accent/10"
                >
                  <span className="font-medium text-white">{t.number}</span>
                  <span className="text-secondary ml-1.5 group-hover:text-accent">{t.name}</span>
                </button>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Features Strip */}
      <section className="border-t border-white/10 bg-black/20 py-8">
        <div className="mx-auto max-w-5xl px-6 grid grid-cols-1 gap-6 sm:grid-cols-3">
          <div className="text-center">
            <div className="text-2xl mb-2">📍</div>
            <h3 className="text-sm font-semibold">Live Location</h3>
            <p className="mt-1 text-xs text-secondary">See where your train is right now on the map</p>
          </div>
          <div className="text-center">
            <div className="text-2xl mb-2">⏱️</div>
            <h3 className="text-sm font-semibold">Delay Prediction</h3>
            <p className="mt-1 text-xs text-secondary">AI-powered delay forecasts with risk assessment</p>
          </div>
          <div className="text-center">
            <div className="text-2xl mb-2">🛤️</div>
            <h3 className="text-sm font-semibold">Full Route</h3>
            <p className="mt-1 text-xs text-secondary">Complete schedule with platform & timing details</p>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/5 py-4 text-center text-xs text-secondary">
        Where is My Train &copy; {new Date().getFullYear()} &middot; Powered by Indian Railways Data
      </footer>
    </main>
  );
}
