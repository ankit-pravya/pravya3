'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { Eye, EyeOff } from 'lucide-react';
import { registerSchema, type RegisterInput } from '@/lib/validations';
import { useAuth } from '@/hooks';

export default function RegisterPage() {
  const router = useRouter();
  const { register: authRegister, isRegistering } = useAuth();
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');

  const { register, handleSubmit, formState: { errors } } = useForm<RegisterInput>({
    resolver: zodResolver(registerSchema),
  });

  const onSubmit = async (data: RegisterInput) => {
    try {
      setError('');
      await authRegister(data);
      router.push('/profile');
    } catch {
      setError('Registration failed. Email or username may already be taken.');
    }
  };

  return (
    <div className="card-static p-8">
      <div className="text-center mb-8">
        <div className="w-12 h-12 bg-pravya-gradient rounded-xl flex items-center justify-center text-white font-bold text-xl mx-auto mb-4">P</div>
        <h1 className="text-2xl font-bold text-[var(--text)]">Create your account</h1>
        <p className="text-sm text-[var(--text-light)] mt-1">Join the verified professional network</p>
      </div>

      {error && <div className="mb-4 p-3 rounded-lg bg-danger-light text-danger text-sm">{error}</div>}

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5">Full Name</label>
          <input {...register('full_name')} className="input-field" placeholder="John Doe" />
          {errors.full_name && <p className="text-xs text-danger mt-1">{errors.full_name.message}</p>}
        </div>
        <div>
          <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5">Username</label>
          <input {...register('username')} className="input-field" placeholder="johndoe" />
          {errors.username && <p className="text-xs text-danger mt-1">{errors.username.message}</p>}
        </div>
        <div>
          <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5">Email</label>
          <input {...register('email')} type="email" className="input-field" placeholder="you@example.com" />
          {errors.email && <p className="text-xs text-danger mt-1">{errors.email.message}</p>}
        </div>
        <div>
          <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5">Password</label>
          <div className="relative">
            <input {...register('password')} type={showPassword ? 'text' : 'password'} className="input-field pr-10" placeholder="8+ chars, uppercase, number, special" />
            <button type="button" onClick={() => setShowPassword(!showPassword)} className="absolute right-3 top-1/2 -translate-y-1/2 text-[var(--text-lighter)]">
              {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
            </button>
          </div>
          {errors.password && <p className="text-xs text-danger mt-1">{errors.password.message}</p>}
        </div>

        <button type="submit" disabled={isRegistering} className="btn-primary w-full">
          {isRegistering ? 'Creating account...' : 'Create Account'}
        </button>
      </form>

      <p className="text-center text-sm text-[var(--text-light)] mt-6">
        Already have an account? <Link href="/login" className="text-pravya-primary font-medium hover:underline">Sign in</Link>
      </p>
    </div>
  );
}
