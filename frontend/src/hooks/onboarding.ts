'use client';

import { useMutation, useQuery } from '@tanstack/react-query';
import { apiGet, apiPost, apiPut } from '@/lib/api';
import type { Skill } from '@/types';

/** Trigger GitHub data import */
export function useGitHubImport() {
  return useMutation({
    mutationFn: () => apiPost('/onboarding/import-github'),
  });
}

/** Fetch available skills catalog for onboarding skill picker */
export function useSkillsCatalog(search?: string, category?: string) {
  return useQuery({
    queryKey: ['skills-catalog', search, category],
    queryFn: () => apiGet<Skill[]>('/skills', { search, category, per_page: 50 }),
    select: res => (res.data as Skill[]) || [],
  });
}

/** Save onboarding step: profile */
export function useSaveOnboardingProfile() {
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => apiPut('/onboarding/step/profile', data),
  });
}

/** Save onboarding step: skills */
export function useSaveOnboardingSkills() {
  return useMutation({
    mutationFn: (data: { skill_slugs: string[]; skill_levels?: Record<string, string> }) =>
      apiPut('/onboarding/step/skills', data),
  });
}

/** Save onboarding step: experience */
export function useSaveOnboardingExperience() {
  return useMutation({
    mutationFn: (data: Array<{ company_name: string; job_title: string; start_date: string; end_date?: string; is_current: boolean }>) =>
      apiPut('/onboarding/step/experience', data),
  });
}

/** Save onboarding step: career goals */
export function useSaveOnboardingCareer() {
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => apiPut('/onboarding/step/career', data),
  });
}

/** Save onboarding step: monetization */
export function useSaveOnboardingMonetization() {
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => apiPut('/onboarding/step/monetization', data),
  });
}

/** Save onboarding step: preferences */
export function useSaveOnboardingPreferences() {
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => apiPut('/onboarding/step/preferences', data),
  });
}

/** Mark onboarding complete */
export function useCompleteOnboarding() {
  return useMutation({
    mutationFn: () => apiPost('/onboarding/complete'),
  });
}

/** Get GitHub OAuth URL */
export function useGitHubAuthUrl() {
  return useQuery({
    queryKey: ['github-auth-url'],
    queryFn: () => apiGet<{ url: string }>('/auth/oauth/github/url'),
    select: res => (res.data as { url: string })?.url,
    enabled: false, // Only fetch on demand
  });
}

/** Get Google OAuth URL */
export function useGoogleAuthUrl() {
  return useQuery({
    queryKey: ['google-auth-url'],
    queryFn: () => apiGet<{ url: string }>('/auth/oauth/google/url'),
    select: res => (res.data as { url: string })?.url,
    enabled: false,
  });
}
