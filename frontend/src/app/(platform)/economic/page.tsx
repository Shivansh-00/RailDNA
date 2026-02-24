import { MobilityChart } from '@/components/charts/MobilityChart';
import { explainabilityData } from '@/lib/mock-data';

export default function AnalyticsPage() {
  return (
    <div className="grid grid-cols-1 gap-4 xl:grid-cols-12">
      <div className="xl:col-span-8"><MobilityChart /></div>
      <section className="surface xl:col-span-4 p-5">
        <h3 className="text-base font-semibold">Delay Factor Attribution</h3>
        <p className="mt-1 text-xs text-secondary">AI-identified contributing factors</p>
        <div className="mt-4 space-y-4">
          {explainabilityData.map((item) => (
            <div key={item.feature}>
              <div className="mb-2 flex justify-between text-sm text-secondary"><span>{item.feature}</span><span>{Math.round(item.value * 100)}%</span></div>
              <div className="h-2 rounded-full bg-white/10"><div className="h-full rounded-full bg-accent" style={{ width: `${item.value * 100}%` }} /></div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
