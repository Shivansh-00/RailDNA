import { LoaderSkeleton } from '@/components/ui/LoaderSkeleton';

export default function Loading() {
  return (
    <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
      <LoaderSkeleton />
      <LoaderSkeleton />
      <LoaderSkeleton />
    </div>
  );
}
