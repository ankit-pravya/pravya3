'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Shield, Briefcase, Target, DollarSign, Settings, User, ArrowRight, ArrowLeft, Check, Github, Search, X, Zap } from 'lucide-react';
import { useProfile } from '@/hooks';
import {
  useSaveOnboardingProfile, useSaveOnboardingSkills, useSaveOnboardingExperience,
  useSaveOnboardingCareer, useSaveOnboardingMonetization, useSaveOnboardingPreferences,
  useCompleteOnboarding, useSkillsCatalog,
} from '@/hooks/onboarding';
import { cn } from '@/lib/utils';
import { Button, Input, TextArea, Select, Toggle, showToast } from '@/components/ui';

const STEPS = [
  { id: 'profile', label: 'Your Profile', icon: User, desc: 'Basic information' },
  { id: 'skills', label: 'Skills', icon: Shield, desc: 'What you know' },
  { id: 'experience', label: 'Experience', icon: Briefcase, desc: "Where you've worked" },
  { id: 'career', label: 'Career Goals', icon: Target, desc: "Where you're heading" },
  { id: 'monetize', label: 'Monetize', icon: DollarSign, desc: 'Earn from expertise' },
  { id: 'preferences', label: 'Preferences', icon: Settings, desc: 'Final touches' },
];

export default function OnboardingPage() {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const { profile } = useProfile();

  const saveProfile = useSaveOnboardingProfile();
  const saveSkills = useSaveOnboardingSkills();
  const saveExperience = useSaveOnboardingExperience();
  const saveCareer = useSaveOnboardingCareer();
  const saveMonetization = useSaveOnboardingMonetization();
  const savePreferences = useSaveOnboardingPreferences();
  const completeOnboarding = useCompleteOnboarding();

  // Local wizard state
  const [form, setForm] = useState({
    full_name: '', username: '', professional_title: '', current_company: '', location: '', remote_preference: 'hybrid', bio: '', pronouns: '',
    selectedSkills: [] as string[], skillLevels: {} as Record<string, string>,
    experiences: [] as Array<{ company_name: string; job_title: string; start_date: string; end_date: string; is_current: boolean }>,
    targetCompanies: [] as string[], desiredRole: '', careerGoal: '', timeline: '6-12 months',
    wantMonetize: false, services: [] as string[], hourlyRate: '',
    openToWork: false, openToCollab: true, hiring: false, interests: [] as string[],
  });

  // Pre-fill from profile (after GitHub import)
  useEffect(() => {
    if (profile) {
      setForm(f => ({
        ...f,
        full_name: profile.full_name || f.full_name,
        username: profile.username || f.username,
        professional_title: profile.professional_title || f.professional_title,
        current_company: profile.current_company || f.current_company,
        location: profile.location || f.location,
        bio: profile.bio || f.bio,
      }));
    }
  }, [profile]);

  const upd = (key: string, value: unknown) => setForm(f => ({ ...f, [key]: value }));

  const canProceed = step === 0 ? form.full_name && form.username : step === 1 ? form.selectedSkills.length >= 3 : true;

  const handleNext = async () => {
    try {
      // Save current step to API
      if (step === 0) await saveProfile.mutateAsync({ full_name: form.full_name, username: form.username, professional_title: form.professional_title, current_company: form.current_company, location: form.location, remote_preference: form.remote_preference, bio: form.bio, pronouns: form.pronouns });
      if (step === 1) await saveSkills.mutateAsync({ skill_slugs: form.selectedSkills });
      if (step === 2 && form.experiences.length > 0) await saveExperience.mutateAsync(form.experiences);
      if (step === 3) await saveCareer.mutateAsync({ target_companies: form.targetCompanies, desired_role: form.desiredRole, career_goal: form.careerGoal, timeline: form.timeline });
      if (step === 4) await saveMonetization.mutateAsync({ want_to_monetize: form.wantMonetize, services: form.services, hourly_rate: form.hourlyRate ? parseFloat(form.hourlyRate) : null });
      if (step === 5) {
        await savePreferences.mutateAsync({ is_open_to_work: form.openToWork, is_open_to_collab: form.openToCollab, is_hiring: form.hiring, interests: form.interests });
        await completeOnboarding.mutateAsync();
        showToast('success', 'Welcome to Pravya!');
        router.push('/profile');
        return;
      }
    } catch {
      showToast('error', 'Failed to save. Please try again.');
      return;
    }
    setStep(s => s + 1);
  };

  const progress = Math.round(((step + 1) / STEPS.length) * 100);

  return (
    <div className="min-h-screen bg-background flex">
      {/* Sidebar */}
      <div className="w-64 bg-[var(--surface)] border-r border-[var(--border-light)] p-5 flex flex-col sticky top-0 h-screen">
        <div className="flex items-center gap-2 mb-8">
          <div className="w-8 h-8 bg-pravya-gradient rounded-lg flex items-center justify-center text-white font-bold text-sm">P</div>
          <span className="text-lg font-bold">Pravya</span>
        </div>

        <p className="text-2xs font-semibold uppercase tracking-wider text-[var(--text-lighter)] mb-3">Setup Progress</p>

        {STEPS.map((s, i) => (
          <div key={s.id} onClick={() => i <= step && setStep(i)}
            className={cn('flex items-center gap-3 px-3 py-2.5 rounded-lg mb-1 transition-all',
              i === step ? 'bg-pravya-gradient-subtle' : '',
              i <= step ? 'cursor-pointer' : 'cursor-default opacity-50'
            )}>
            <div className={cn('w-7 h-7 rounded-lg flex items-center justify-center',
              i < step ? 'bg-success text-white' : i === step ? 'bg-pravya-primary text-white' : 'bg-[var(--border-light)] text-[var(--text-lighter)]'
            )}>
              {i < step ? <Check className="w-4 h-4" /> : <s.icon className="w-4 h-4" />}
            </div>
            <div>
              <p className={cn('text-xs font-medium', i === step ? 'text-pravya-primary' : i < step ? 'text-[var(--text)]' : 'text-[var(--text-lighter)]')}>{s.label}</p>
              <p className="text-2xs text-[var(--text-lighter)]">{s.desc}</p>
            </div>
          </div>
        ))}

        <div className="mt-auto bg-[var(--surface-hover)] rounded-lg p-3">
          <div className="flex justify-between mb-1.5">
            <span className="text-xs font-semibold text-[var(--text-secondary)]">Progress</span>
            <span className="text-xs font-bold text-pravya-primary">{progress}%</span>
          </div>
          <div className="h-1.5 bg-[var(--border)] rounded-full overflow-hidden">
            <div className="h-full bg-pravya-gradient rounded-full transition-all duration-500" style={{ width: `${progress}%` }} />
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="h-16 border-b border-[var(--border-light)] bg-[var(--surface)] flex items-center justify-between px-6">
          <div>
            <h1 className="text-lg font-bold">{STEPS[step]?.label}</h1>
            <p className="text-xs text-[var(--text-light)]">Step {step + 1} of {STEPS.length}</p>
          </div>
          <div className="flex gap-2">
            {step > 0 && <Button variant="secondary" onClick={() => setStep(s => s - 1)} icon={<ArrowLeft className="w-4 h-4" />}>Back</Button>}
            <Button onClick={handleNext} disabled={!canProceed} loading={saveProfile.isPending || saveSkills.isPending || completeOnboarding.isPending}
              icon={step === STEPS.length - 1 ? <Zap className="w-4 h-4" /> : <ArrowRight className="w-4 h-4" />}>
              {step === STEPS.length - 1 ? 'Complete Setup' : 'Continue'}
            </Button>
          </div>
        </div>

        {/* Step content */}
        <div className="flex-1 p-6 overflow-auto">
          <div className="max-w-2xl mx-auto animate-fade-in" key={step}>
            {step === 0 && (
              <div className="space-y-4">
                <div className="card-static p-5 space-y-4">
                  <h3 className="font-semibold border-b border-[var(--border-light)] pb-3">Basic Information</h3>
                  <div className="grid grid-cols-2 gap-4">
                    <Input label="Full Name *" value={form.full_name} onChange={e => upd('full_name', (e.target as HTMLInputElement).value)} />
                    <Input label="Username *" value={form.username} onChange={e => upd('username', (e.target as HTMLInputElement).value)} hint={form.username ? `pravya.com/u/${form.username}` : ''} />
                    <Input label="Professional Title" value={form.professional_title} onChange={e => upd('professional_title', (e.target as HTMLInputElement).value)} placeholder="e.g., Senior Engineer" />
                    <Input label="Company" value={form.current_company} onChange={e => upd('current_company', (e.target as HTMLInputElement).value)} />
                    <Input label="Location" value={form.location} onChange={e => upd('location', (e.target as HTMLInputElement).value)} placeholder="City, Country" />
                    <Input label="Pronouns" value={form.pronouns} onChange={e => upd('pronouns', (e.target as HTMLInputElement).value)} placeholder="e.g., she/her" />
                  </div>
                  <TextArea label="Bio" value={form.bio} onChange={e => upd('bio', (e.target as HTMLTextAreaElement).value)} rows={3} placeholder="Tell the world about yourself..." maxLength={5000} charCount />
                </div>
              </div>
            )}

            {step === 1 && (
              <div className="space-y-4">
                <div className="card-static p-5">
                  <h3 className="font-semibold mb-3">Your Skills ({form.selectedSkills.length} selected — minimum 3)</h3>
                  {form.selectedSkills.length > 0 && (
                    <div className="flex flex-wrap gap-2 mb-4 p-3 rounded-lg bg-[var(--surface-hover)]">
                      {form.selectedSkills.map(s => (
                        <span key={s} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-pravya-gradient-subtle text-pravya-primary text-xs font-semibold border border-pravya-primary/20">
                          {s}
                          <button onClick={() => upd('selectedSkills', form.selectedSkills.filter(x => x !== s))}><X className="w-3 h-3" /></button>
                        </span>
                      ))}
                    </div>
                  )}
                  <p className="text-xs text-[var(--text-lighter)] mb-3">Click skills to add them:</p>
                  <div className="flex flex-wrap gap-1.5">
                    {['Python', 'JavaScript', 'TypeScript', 'Java', 'Go', 'Rust', 'React', 'Next.js', 'Vue.js', 'Angular', 'Django', 'FastAPI', 'Spring Boot', 'PostgreSQL', 'MongoDB', 'Redis', 'AWS', 'Docker', 'Kubernetes', 'Terraform', 'System Design', 'Machine Learning', 'GraphQL', 'CI/CD'].filter(s => !form.selectedSkills.includes(s)).map(s => (
                      <button key={s} onClick={() => upd('selectedSkills', [...form.selectedSkills, s])}
                        className="px-3 py-1.5 rounded-full text-xs font-medium border border-[var(--border)] hover:border-pravya-primary hover:bg-pravya-gradient-subtle hover:text-pravya-primary transition-all">
                        {s}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {step === 2 && (
              <div className="space-y-4">
                <div className="p-3 rounded-lg bg-warning-light text-warning text-xs">
                  Add your recent positions. You can add full details later in your profile.
                </div>
                <div className="card-static p-5">
                  <h3 className="font-semibold mb-3">Work Experience</h3>
                  {form.experiences.map((e, i) => (
                    <div key={i} className="flex items-center justify-between p-3 rounded-lg border border-[var(--border-light)] mb-2">
                      <div><p className="font-semibold text-sm">{e.job_title}</p><p className="text-xs text-[var(--text-light)]">{e.company_name}</p></div>
                      <button onClick={() => upd('experiences', form.experiences.filter((_, j) => j !== i))} className="text-[var(--text-lighter)]"><X className="w-4 h-4" /></button>
                    </div>
                  ))}
                  <Button variant="secondary" className="w-full mt-2" onClick={() => upd('experiences', [...form.experiences, { company_name: 'Company', job_title: 'Role', start_date: '2023-01-01', end_date: '', is_current: true }])}>+ Add Experience</Button>
                  <p className="text-xs text-[var(--text-lighter)] text-center mt-2">You can skip this step.</p>
                </div>
              </div>
            )}

            {step === 3 && (
              <div className="space-y-4">
                <div className="p-3 rounded-lg bg-info-light text-info text-xs">
                  This powers Career Intelligence — skill gap analysis, salary data, and personalized action plans.
                </div>
                <div className="card-static p-5 space-y-4">
                  <h3 className="font-semibold">Career Direction</h3>
                  <Select label="Desired Role" value={form.desiredRole} onChange={e => upd('desiredRole', (e.target as HTMLSelectElement).value)} options={['Software Engineer', 'Senior Software Engineer', 'Staff Engineer', 'Frontend Engineer', 'Backend Engineer', 'Full-Stack Engineer', 'DevOps Engineer', 'ML Engineer', 'Engineering Manager'].map(r => ({ value: r, label: r }))} />
                  <Select label="Primary Goal" value={form.careerGoal} onChange={e => upd('careerGoal', (e.target as HTMLSelectElement).value)} options={[{ value: 'level_up', label: 'Level up at current company' }, { value: 'new_role', label: 'Land a new role' }, { value: 'faang', label: 'Break into Big Tech' }, { value: 'startup', label: 'Join a startup' }, { value: 'freelance', label: 'Go freelance' }]} />
                  <Select label="Timeline" value={form.timeline} onChange={e => upd('timeline', (e.target as HTMLSelectElement).value)} options={[{ value: '0-3 months', label: '0-3 months' }, { value: '3-6 months', label: '3-6 months' }, { value: '6-12 months', label: '6-12 months' }, { value: '1-2 years', label: '1-2 years' }]} />
                </div>
              </div>
            )}

            {step === 4 && (
              <div className="space-y-4">
                <div className="p-3 rounded-lg bg-warning-light text-warning text-xs">
                  Top experts earn $2K-$10K/month through mock interviews, code reviews, consulting, and teaching.
                </div>
                <div className="card-static p-5">
                  <h3 className="font-semibold mb-4">Want to monetize your skills?</h3>
                  <div className="flex gap-3 mb-4">
                    {[{ v: true, l: 'Yes, sign me up!' }, { v: false, l: 'Not right now' }].map(o => (
                      <button key={String(o.v)} onClick={() => upd('wantMonetize', o.v)}
                        className={cn('flex-1 p-4 rounded-xl border-2 text-center transition-all', form.wantMonetize === o.v ? 'border-pravya-primary bg-pravya-gradient-subtle' : 'border-[var(--border)]')}>
                        <p className={cn('font-bold text-sm', form.wantMonetize === o.v ? 'text-pravya-primary' : '')}>{o.l}</p>
                      </button>
                    ))}
                  </div>
                  {form.wantMonetize && <Input label="Hourly Rate (USD)" value={form.hourlyRate} onChange={e => upd('hourlyRate', (e.target as HTMLInputElement).value)} placeholder="e.g., 150" />}
                </div>
              </div>
            )}

            {step === 5 && (
              <div className="space-y-4">
                <div className="card-static p-5 space-y-1">
                  <h3 className="font-semibold mb-3">Profile Visibility</h3>
                  <Toggle label="Open to Work" description="Show recruiters you're available" checked={form.openToWork} onChange={v => upd('openToWork', v)} />
                  <Toggle label="Open to Collaboration" description="Side projects & open-source" checked={form.openToCollab} onChange={v => upd('openToCollab', v)} />
                  <Toggle label="Hiring" description="Actively recruiting for your team" checked={form.hiring} onChange={v => upd('hiring', v)} />
                </div>
                <div className="card-static p-5">
                  <h3 className="font-semibold mb-3">Interests</h3>
                  <div className="flex flex-wrap gap-2">
                    {['Open Source', 'System Design', 'AI/ML', 'Web3', 'DevOps', 'Mobile', 'Cybersecurity', 'Frontend', 'Backend', 'Cloud', 'Startups'].map(i => (
                      <button key={i} onClick={() => upd('interests', form.interests.includes(i) ? form.interests.filter(x => x !== i) : [...form.interests, i])}
                        className={cn('px-3 py-1.5 rounded-full text-xs font-medium border transition-all', form.interests.includes(i) ? 'border-pravya-primary bg-pravya-gradient-subtle text-pravya-primary' : 'border-[var(--border)] text-[var(--text-secondary)]')}>
                        {i}
                      </button>
                    ))}
                  </div>
                </div>
                <div className="p-4 rounded-lg bg-success-light text-center">
                  <p className="text-2xl mb-1">🎉</p>
                  <p className="font-bold text-success">You're all set!</p>
                  <p className="text-xs text-success/80 mt-1">Click "Complete Setup" to launch your profile.</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
