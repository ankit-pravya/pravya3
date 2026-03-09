'use client';

import { useEffect } from 'react';

export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-background p-4">
      <div className="text-center max-w-md">
        <div className="w-16 h-16 bg-danger-light rounded-2xl flex items-center justify-center text-danger text-2xl mx-auto mb-6">!</div>
        <h1 className="text-2xl font-bold text-[var(--text)] mb-2">Something went wrong</h1>
        <p className="text-[var(--text-secondary)] mb-6">An unexpected error occurred. Please try again.</p>
        <button onClick={reset} className="btn-primary">Try Again</button>
      </div>
    </div>
  );
}
