interface ErrorFallbackProps {
  title?: string;
  message: string;
}

export function ErrorFallback({ title = 'Something went wrong', message }: ErrorFallbackProps) {
  return (
    <div role="alert" className="surface border-risk/40 p-6 text-center">
      <div className="text-4xl mb-3">😟</div>
      <h3 className="text-lg font-bold text-risk">{title}</h3>
      <p className="mt-2 text-sm text-secondary max-w-md mx-auto">{message}</p>
    </div>
  );
}
