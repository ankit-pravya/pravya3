'use client';

import { useState } from 'react';
import Link from 'next/link';
import { ArrowLeft, Mail } from 'lucide-react';

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [sent, setSent] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/auth/forgot-password`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email }),
      });
      setSent(true);
    } finally { setLoading(false); }
  };

  return (
    <div className="card-static p-8">
      <div className="text-center mb-8">
        <div className="w-12 h-12 bg-pravya-gradient rounded-xl flex items-center justify-center text-white font-bold text-xl mx-auto mb-4">P</div>
        {sent ? (
          <>
            <Mail className="w-10 h-10 text-pravya-primary mx-auto mb-3" />
            <h1 className="text-2xl font-bold text-[var(--text)]">Check your email</h1>
            <p className="text-sm text-[var(--text-light)] mt-2">If an account exists for {email}, we sent a reset link.</p>
          </>
        ) : (
          <>
            <h1 className="text-2xl font-bold text-[var(--text)]">Reset password</h1>
            <p className="text-sm text-[var(--text-light)] mt-1">Enter your email and we&apos;ll send a reset link.</p>
          </>
        )}
      </div>
      {!sent && (
        <form onSubmit={handleSubmit} className="space-y-4">
          <input type="email" className="input-field" placeholder="you@example.com" value={email} onChange={e => setEmail(e.target.value)} required />
          <button type="submit" disabled={loading} className="btn-primary w-full">{loading ? 'Sending...' : 'Send Reset Link'}</button>
        </form>
      )}
      <p className="text-center mt-6">
        <Link href="/login" className="text-sm text-pravya-primary hover:underline flex items-center justify-center gap-1"><ArrowLeft className="w-4 h-4" /> Back to login</Link>
      </p>
    </div>
  );
}
