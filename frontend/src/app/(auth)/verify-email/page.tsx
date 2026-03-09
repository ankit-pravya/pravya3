'use client';

import { useEffect, useState } from 'react';
import { useSearchParams } from 'next/navigation';
import Link from 'next/link';
import { Check, X } from 'lucide-react';

export default function VerifyEmailPage() {
  const searchParams = useSearchParams();
  const [status, setStatus] = useState<'loading' | 'success' | 'error'>('loading');

  useEffect(() => {
    const token = searchParams.get('token');
    if (!token) { setStatus('error'); return; }

    (async () => {
      try {
        const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/auth/verify-email?token=${token}`, { method: 'POST' });
        setStatus(res.ok ? 'success' : 'error');
      } catch { setStatus('error'); }
    })();
  }, [searchParams]);

  return (
    <div className="card-static p-8 text-center">
      <div className="w-12 h-12 bg-pravya-gradient rounded-xl flex items-center justify-center text-white font-bold text-xl mx-auto mb-6">P</div>
      {status === 'loading' && <p className="text-[var(--text-light)]">Verifying your email...</p>}
      {status === 'success' && (
        <>
          <div className="w-16 h-16 bg-success-light rounded-full flex items-center justify-center mx-auto mb-4"><Check className="w-8 h-8 text-success" /></div>
          <h1 className="text-xl font-bold text-[var(--text)]">Email Verified!</h1>
          <p className="text-sm text-[var(--text-light)] mt-2">Your email has been verified successfully.</p>
          <Link href="/dashboard" className="btn-primary mt-4 inline-flex">Go to Dashboard</Link>
        </>
      )}
      {status === 'error' && (
        <>
          <div className="w-16 h-16 bg-danger-light rounded-full flex items-center justify-center mx-auto mb-4"><X className="w-8 h-8 text-danger" /></div>
          <h1 className="text-xl font-bold text-[var(--text)]">Verification Failed</h1>
          <p className="text-sm text-[var(--text-light)] mt-2">The link may have expired. Please request a new one.</p>
          <Link href="/login" className="btn-primary mt-4 inline-flex">Back to Login</Link>
        </>
      )}
    </div>
  );
}
