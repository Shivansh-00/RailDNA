import './globals.css';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Where is My Train | Live Indian Railways Tracking',
  description: 'Track any Indian Railway train in real-time. Get live status, delays, route, and platform info instantly.'
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body>{children}</body>
    </html>
  );
}
