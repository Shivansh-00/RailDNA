interface ErrorFallbackProps {
  title?: string;
  message: string;
}

export function ErrorFallback({ title = 'Data Stream Interrupted', message }: ErrorFallbackProps) {
  return (
    <div role="alert" className="surface border-risk/40 p-5">
      <h3 className="text-lg font-semibold text-risk">{title}</h3>
      <p className="mt-2 text-sm text-secondary">{message}</p>
    </div>
  );
}
