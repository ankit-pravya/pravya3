'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { apiGet, apiPost, apiPut, apiDelete } from '@/lib/api';
import { useAuthStore } from '@/stores';
import type {
  User, UserSkill, WorkExperience, EducationEntry, Certification,
  PortfolioProject, AssessmentAttempt, Activity, PrivacySettings,
  PublicProfile, ProfileUpdate,
} from '@/types';

/* ─── Auth Hook ──────────────────────────────── */
export function useAuth() {
  const { login: storeLogin, logout: storeLogout, user, isAuthenticated } = useAuthStore();

  const loginMutation = useMutation({
    mutationFn: async (data: { email: string; password: string }) => {
      const res = await apiPost<{
        access_token: string;
        refresh_token: string;
        user: User;
      }>('/auth/login', data);
      return res.data;
    },
    onSuccess: (data) => {
      if (data) storeLogin(data.user, data.access_token, data.refresh_token);
    },
  });

  const registerMutation = useMutation({
    mutationFn: async (data: { email: string; password: string; full_name: string; username: string }) => {
      const res = await apiPost<{
        access_token: string;
        refresh_token: string;
        user: User;
      }>('/auth/register', data);
      return res.data;
    },
    onSuccess: (data) => {
      if (data) storeLogin(data.user, data.access_token, data.refresh_token);
    },
  });

  return {
    user,
    isAuthenticated,
    login: loginMutation.mutateAsync,
    register: registerMutation.mutateAsync,
    logout: storeLogout,
    isLoggingIn: loginMutation.isPending,
    isRegistering: registerMutation.isPending,
    loginError: loginMutation.error,
    registerError: registerMutation.error,
  };
}

/* ─── Profile Hook ───────────────────────────── */
export function useProfile() {
  const queryClient = useQueryClient();

  const profileQuery = useQuery({
    queryKey: ['profile', 'me'],
    queryFn: () => apiGet<User>('/profile/me'),
    select: (res) => res.data,
  });

  const updateMutation = useMutation({
    mutationFn: (data: ProfileUpdate) => apiPut('/profile/me', data),
    onMutate: async (newData) => {
      await queryClient.cancelQueries({ queryKey: ['profile', 'me'] });
      const previous = queryClient.getQueryData(['profile', 'me']);
      queryClient.setQueryData(['profile', 'me'], (old: unknown) => {
        if (old && typeof old === 'object' && 'data' in old) {
          return { ...old, data: { ...(old as { data: User }).data, ...newData } };
        }
        return old;
      });
      return { previous };
    },
    onError: (_err, _data, context) => {
      if (context?.previous) {
        queryClient.setQueryData(['profile', 'me'], context.previous);
      }
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ['profile', 'me'] });
    },
  });

  return {
    profile: profileQuery.data as User | undefined,
    isLoading: profileQuery.isLoading,
    error: profileQuery.error,
    updateProfile: updateMutation.mutateAsync,
    isUpdating: updateMutation.isPending,
  };
}

/* ─── Public Profile Hook ────────────────────── */
export function usePublicProfile(username: string) {
  return useQuery({
    queryKey: ['profile', 'public', username],
    queryFn: () => apiGet<PublicProfile>(`/profile/${username}`),
    select: (res) => res.data as PublicProfile,
    enabled: !!username,
  });
}

/* ─── Skills Hook ────────────────────────────── */
export function useMySkills() {
  const queryClient = useQueryClient();

  const skillsQuery = useQuery({
    queryKey: ['skills', 'me'],
    queryFn: () => apiGet<UserSkill[]>('/profile/me/skills'),
    select: (res) => res.data as UserSkill[],
  });

  const addSkillMutation = useMutation({
    mutationFn: (data: { skill_id: string; visibility?: string }) =>
      apiPost('/profile/me/skills', data),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ['skills', 'me'] }),
  });

  const removeSkillMutation = useMutation({
    mutationFn: (skillId: string) => apiDelete(`/profile/me/skills/${skillId}`),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ['skills', 'me'] }),
  });

  return {
    skills: skillsQuery.data ?? [],
    isLoading: skillsQuery.isLoading,
    addSkill: addSkillMutation.mutateAsync,
    removeSkill: removeSkillMutation.mutateAsync,
  };
}

/* ─── Experience Hook ────────────────────────── */
export function useExperiences() {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: ['experiences'],
    queryFn: () => apiGet<WorkExperience[]>('/profile/me/experience'),
    select: (res) => res.data as WorkExperience[],
  });

  const addMutation = useMutation({
    mutationFn: (data: Partial<WorkExperience>) => apiPost('/profile/me/experience', data),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ['experiences'] }),
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, ...data }: Partial<WorkExperience> & { id: string }) =>
      apiPut(`/profile/me/experience/${id}`, data),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ['experiences'] }),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => apiDelete(`/profile/me/experience/${id}`),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ['experiences'] }),
  });

  return {
    experiences: query.data ?? [],
    isLoading: query.isLoading,
    addExperience: addMutation.mutateAsync,
    updateExperience: updateMutation.mutateAsync,
    deleteExperience: deleteMutation.mutateAsync,
  };
}

/* ─── Assessments Hook ───────────────────────── */
export function useAssessments() {
  return useQuery({
    queryKey: ['assessments', 'me'],
    queryFn: () => apiGet<AssessmentAttempt[]>('/profile/me/assessments'),
    select: (res) => res.data as AssessmentAttempt[],
  });
}

/* ─── Activity Hook ──────────────────────────── */
export function useActivity(username: string) {
  return useQuery({
    queryKey: ['activity', username],
    queryFn: () => apiGet<Activity[]>(`/profile/${username}/activity`),
    select: (res) => res.data as Activity[],
    enabled: !!username,
  });
}

/* ─── Privacy Hook ───────────────────────────── */
export function usePrivacySettings() {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: ['privacy'],
    queryFn: () => apiGet<PrivacySettings>('/profile/me/privacy'),
    select: (res) => res.data as PrivacySettings,
  });

  const updateMutation = useMutation({
    mutationFn: (data: Partial<PrivacySettings>) => apiPut('/profile/me/privacy', data),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ['privacy'] }),
  });

  return {
    settings: query.data,
    isLoading: query.isLoading,
    updateSettings: updateMutation.mutateAsync,
  };
}
