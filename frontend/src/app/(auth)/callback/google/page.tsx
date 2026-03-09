'use client';

import { useEffect, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { apiPost } from '@/lib/api';
import { useAuthStore } from '@/stores';

export default function GoogleCallbackPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [error, setError] = useState('');
  const { login } = useAuthStore();

  useEffect(() => {
    const code = searchParams.get('code');
    const errorParam = searchParams.get('error');

    if (errorParam) {
      setError(`Google auth denied: ${errorParam}`);
      return;
    }

    if (!code) {
      setError('No authorization code received from Google');
      return;
    }

    (async () => {
      try {
        const res = await apiPost<any>(`/auth/oauth/google/callback?code=${encodeURIComponent(code)}`);

        if (res.success && res.data) {
          const { access_token, refresh_token, is_new_user, user } = res.data;
          login(user, access_token, refresh_token);
          router.replace(is_new_user ? '/onboarding' : '/dashboard');
        } else {
          setError('Authentication failed');
        }
      } catch (err: any) {
        setError(err?.response?.data?.errors?.[0]?.message || 'Authentication failed');
      }
    })();
  }, [searchParams, router, login]);

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background p-4">
        <div className="text-center max-w-md">
          <div className="w-16 h-16 bg-danger-light rounded-2xl flex items-center justify-center text-2xl mx-auto mb-6">!</div>
          <h1 className="text-xl font-bold text-[var(--text)] mb-2">Authentication Failed</h1>
          <p className="text-sm text-[var(--text-light)] mb-6">{error}</p>
          <a href="/login" className="btn-primary">Back to Login</a>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-background">
      <div className="text-center">
        <div className="w-12 h-12 bg-pravya-gradient rounded-xl flex items-center justify-center animate-pulse mx-auto mb-4">
          <span className="text-white font-bold text-xl">P</span>
        </div>
        <p className="text-sm text-[var(--text-light)]">Authenticating with Google...</p>
      </div>
    </div>
  );
}
