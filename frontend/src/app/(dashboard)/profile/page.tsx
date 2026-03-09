'use client';

import { useProfile, useMySkills, useExperiences } from '@/hooks';
import ProfileHero from '@/components/profile/ProfileHero';
import SkillsMatrix from '@/components/profile/SkillsMatrix';
import {
  ExperienceTimeline, EducationSection, CertificationsSection,
  PortfolioGrid, ActivityFeed,
} from '@/components/profile/ProfileSections';

export default function ProfilePage() {
  const { profile, isLoading } = useProfile();
  const { skills, isLoading: skillsLoading } = useMySkills();
  const { experiences, isLoading: expLoading } = useExperiences();

  if (isLoading) {
    return <ProfileSkeleton />;
  }

  if (!profile) {
    return <div className="text-center py-20 text-[var(--text-light)]">Unable to load profile</div>;
  }

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Hero */}
      <ProfileHero user={profile} isOwner />

      {/* Two-column layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main content */}
        <div className="lg:col-span-2 space-y-6">
          <SkillsMatrix skills={skills} isOwner />
          <ExperienceTimeline experiences={experiences} isOwner />
          <PortfolioGrid projects={[]} isOwner />
        </div>

        {/* Sidebar widgets */}
        <div className="space-y-6">
          {/* Career Intelligence placeholder */}
          <div className="card-static p-6">
            <h3 className="text-sm font-semibold text-[var(--text)] mb-4">Career Intelligence</h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between text-sm">
                <span className="text-[var(--text-secondary)]">Market demand</span>
                <span className="text-success font-medium">High</span>
              </div>
              <div className="flex items-center justify-between text-sm">
                <span className="text-[var(--text-secondary)]">Salary range</span>
                <span className="font-medium text-[var(--text)]">$120k–$180k</span>
              </div>
            </div>
          </div>

          {/* Monetization snapshot */}
          <div className="card-static p-6">
            <h3 className="text-sm font-semibold text-[var(--text)] mb-4">Earnings</h3>
            <p className="text-2xl font-bold text-[var(--text)]">$2,450</p>
            <p className="text-xs text-[var(--text-lighter)] mt-0.5">Total earned this month</p>
            <div className="mt-4 space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-[var(--text-light)]">Code Reviews</span>
                <span className="text-[var(--text)]">$1,200</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-[var(--text-light)]">Mock Interviews</span>
                <span className="text-[var(--text)]">$850</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-[var(--text-light)]">Consulting</span>
                <span className="text-[var(--text)]">$400</span>
              </div>
            </div>
          </div>

          <EducationSection education={[]} isOwner />
          <CertificationsSection certifications={[]} isOwner />
        </div>
      </div>
    </div>
  );
}

function ProfileSkeleton() {
  return (
    <div className="space-y-6">
      <div className="card-static overflow-hidden">
        <div className="skeleton h-48 rounded-none" />
        <div className="p-6">
          <div className="skeleton w-32 h-32 rounded-full -mt-16 mb-4" />
          <div className="skeleton h-8 w-48 mb-2" />
          <div className="skeleton h-5 w-64 mb-4" />
          <div className="skeleton h-4 w-96" />
        </div>
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="card-static p-6"><div className="skeleton h-64" /></div>
          <div className="card-static p-6"><div className="skeleton h-48" /></div>
        </div>
        <div className="space-y-6">
          <div className="card-static p-6"><div className="skeleton h-48" /></div>
          <div className="card-static p-6"><div className="skeleton h-32" /></div>
        </div>
      </div>
    </div>
  );
}
