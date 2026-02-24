import type { Config } from 'tailwindcss';

const config: Config = {
  darkMode: ['class'],
  content: ['./src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        bg: '#0B0F14',
        card: '#111827',
        accent: '#3B82F6',
        positive: '#22C55E',
        risk: '#EF4444',
        secondary: '#9CA3AF'
      },
      boxShadow: {
        soft: '0 10px 30px rgba(11,15,20,0.35)',
      },
      backgroundImage: {
        'hero-glow': 'radial-gradient(circle at 30% 15%, rgba(59,130,246,.25), transparent 50%), radial-gradient(circle at 70% 5%, rgba(34,197,94,.15), transparent 40%), radial-gradient(circle at 50% 80%, rgba(99,102,241,.15), transparent 50%)'
      }
    }
  },
  plugins: []
};

export default config;
