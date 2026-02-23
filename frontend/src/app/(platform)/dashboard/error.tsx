'use client';

import { ErrorFallback } from '@/components/states/ErrorFallback';

export default function Error({ error }: { error: Error }) {
  return <ErrorFallback message={error.message} />;
}
