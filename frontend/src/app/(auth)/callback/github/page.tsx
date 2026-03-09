'use client';

import { useEffect, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { apiPost, setAccessToken } from '@/lib/api';
import { useAuthStore } from '@/stores';

export default function GitHubCallbackPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [error, setError] = useState('');
  const { login } = useAuthStore();

  useEffect(() => {
    const code = searchParams.get('code');
    const errorParam = searchParams.get('error');

    if (errorParam) {
      setError(`GitHub auth denied: ${searchParams.get('error_description') || errorParam}`);
      return;
    }

    if (!code) {
      setError('No authorization code received from GitHub');
      return;
    }

    // Exchange code for tokens
    (async () => {
      try {
        const res = await apiPost<{
          access_token: string;
          refresh_token: string;
          is_new_user: boolean;
          github_access_token: string;
          user: { id: string; email: string; full_name: string; username: string; profile_photo_url: string | null };
        }>(`/auth/oauth/github/callback?code=${encodeURIComponent(code)}`);

        if (res.success && res.data) {
          const { access_token, refresh_token, is_new_user, user } = res.data as any;

          // Store tokens
          login(user, access_token, refresh_token);

          if (is_new_user) {
            // New user → trigger GitHub import then go to onboarding
            try {
              setAccessToken(access_token);
              await apiPost('/onboarding/import-github');
            } catch {
              // Import may fail, but continue to onboarding
            }
            router.replace('/onboarding');
          } else {
            // Existing user → go to profile
            router.replace('/dashboard');
          }
        } else {
          setError('Authentication failed. Please try again.');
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
        <p className="text-sm text-[var(--text-light)]">Authenticating with GitHub...</p>
      </div>
    </div>
  );
}
