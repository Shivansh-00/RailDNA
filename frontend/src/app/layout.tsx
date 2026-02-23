import './globals.css';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'RailDNA | Mobility Intelligence',
  description: 'AI-powered railway mobility intelligence platform'
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body>{children}</body>
    </html>
  );
}
