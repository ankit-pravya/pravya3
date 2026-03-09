'use client';

import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { ArrowLeft, Save } from 'lucide-react';
import Link from 'next/link';
import { useProfile } from '@/hooks';
import { profileUpdateSchema, type ProfileUpdateInput } from '@/lib/validations';
import { Button, Input, TextArea, Select, Toggle, showToast } from '@/components/ui';

export default function ProfileEditPage() {
  const { profile, isLoading, updateProfile, isUpdating } = useProfile();

  const { register, handleSubmit, formState: { errors, isDirty }, watch, setValue } = useForm<ProfileUpdateInput>({
    resolver: zodResolver(profileUpdateSchema),
    values: profile ? {
      full_name: profile.full_name,
      professional_title: profile.professional_title || '',
      current_company: profile.current_company || '',
      location: profile.location || '',
      remote_preference: profile.remote_preference as 'remote' | 'hybrid' | 'onsite' | undefined,
      bio: profile.bio || '',
      pronouns: profile.pronouns || '',
      website_url: profile.website_url || '',
      linkedin_url: profile.linkedin_url || '',
      github_url: profile.github_url || '',
      twitter_url: profile.twitter_url || '',
      is_open_to_work: profile.is_open_to_work,
      is_hiring: profile.is_hiring,
      is_open_to_collab: profile.is_open_to_collab,
    } : undefined,
  });

  const onSubmit = async (data: ProfileUpdateInput) => {
    try {
      await updateProfile(data);
      showToast('success', 'Profile updated successfully');
    } catch {
      showToast('error', 'Failed to update profile');
    }
  };

  if (isLoading) {
    return <div className="animate-pulse space-y-6"><div className="skeleton h-12 w-48" /><div className="skeleton h-96" /></div>;
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="flex items-center gap-4">
        <Link href="/profile" className="btn-ghost"><ArrowLeft className="w-4 h-4" /></Link>
        <h1 className="text-2xl font-bold text-[var(--text)]">Edit Profile</h1>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Basic Info */}
        <section className="card-static p-6 space-y-4">
          <h2 className="text-lg font-semibold text-[var(--text)] border-b border-[var(--border-light)] pb-3">Basic Information</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input label="Full Name" {...register('full_name')} error={errors.full_name?.message} />
            <Input label="Pronouns" {...register('pronouns')} placeholder="e.g., she/her" />
            <Input label="Professional Title" {...register('professional_title')} placeholder="e.g., Senior Full-Stack Engineer" />
            <Input label="Current Company" {...register('current_company')} />
            <Input label="Location" {...register('location')} placeholder="City, Country" />
            <Select label="Work Preference" {...register('remote_preference')} options={[
              { value: 'remote', label: 'Remote' },
              { value: 'hybrid', label: 'Hybrid' },
              { value: 'onsite', label: 'On-site' },
            ]} />
          </div>
          <TextArea label="Bio" {...register('bio')} rows={4} maxLength={5000} charCount placeholder="Tell the world about yourself..." error={errors.bio?.message} />
        </section>

        {/* Links */}
        <section className="card-static p-6 space-y-4">
          <h2 className="text-lg font-semibold text-[var(--text)] border-b border-[var(--border-light)] pb-3">Social & Links</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input label="Website" {...register('website_url')} placeholder="https://yoursite.com" error={errors.website_url?.message} />
            <Input label="LinkedIn" {...register('linkedin_url')} placeholder="https://linkedin.com/in/..." error={errors.linkedin_url?.message} />
            <Input label="GitHub" {...register('github_url')} placeholder="https://github.com/..." error={errors.github_url?.message} />
            <Input label="Twitter / X" {...register('twitter_url')} placeholder="https://twitter.com/..." error={errors.twitter_url?.message} />
          </div>
        </section>

        {/* Status */}
        <section className="card-static p-6 space-y-4">
          <h2 className="text-lg font-semibold text-[var(--text)] border-b border-[var(--border-light)] pb-3">Availability Status</h2>
          <Toggle
            label="Open to Work"
            description="Show recruiters you're available for opportunities"
            checked={watch('is_open_to_work') ?? false}
            onChange={(v) => setValue('is_open_to_work', v, { shouldDirty: true })}
          />
          <Toggle
            label="Hiring"
            description="Show that you're actively recruiting"
            checked={watch('is_hiring') ?? false}
            onChange={(v) => setValue('is_hiring', v, { shouldDirty: true })}
          />
          <Toggle
            label="Open to Collaboration"
            description="Open to side projects and open-source collaboration"
            checked={watch('is_open_to_collab') ?? false}
            onChange={(v) => setValue('is_open_to_collab', v, { shouldDirty: true })}
          />
        </section>

        {/* Save */}
        <div className="flex justify-end gap-3">
          <Link href="/profile"><Button variant="secondary">Cancel</Button></Link>
          <Button type="submit" loading={isUpdating} disabled={!isDirty} icon={<Save className="w-4 h-4" />}>
            Save Changes
          </Button>
        </div>
      </form>
    </div>
  );
}
