'use client';

import { useEffect, useState } from 'react';
import ProfileHero from '@/components/profile/ProfileHero';
import SkillsMatrix from '@/components/profile/SkillsMatrix';
import {
  ExperienceTimeline, EducationSection, CertificationsSection,
  PortfolioGrid, ActivityFeed,
} from '@/components/profile/ProfileSections';
import {
  GitHubSection, PublicationsSection, AwardsSection, RecommendationsSection,
  CodingPlatformsSection, ToolsSection, ServicesSection, CaseStudiesSection,
  OSSSection, LanguagesSection, VolunteerSection, VideoIntroSection,
  ContactFormSection, ResumeDownloadButton, ProfileShareSection,
} from '@/components/profile/ExtendedSections';
import type { PublicProfile } from '@/types';

interface ExtendedData {
  publications?: any[];
  awards?: any[];
  recommendations?: any[];
  github?: any;
  coding_platforms?: any[];
  tools?: any[];
  languages?: any[];
  volunteer?: any[];
  services?: any[];
  case_studies?: any[];
  oss_contributions?: any[];
  availability?: any;
  video_introduction?: any;
}

interface Props {
  initialData: PublicProfile | null;
  username: string;
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export default function PublicProfileClient({ initialData, username }: Props) {
  const [extended, setExtended] = useState<ExtendedData>({});

  useEffect(() => {
    if (initialData) {
      fetch(`${API_URL}/api/v1/profile/me/publications/public/${username}`)
        .then(r => r.json())
        .then(j => { if (j.success) setExtended(j.data); })
        .catch(() => {});
    }
  }, [username, initialData]);

  if (!initialData) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-[var(--text)]">Profile Not Found</h1>
          <p className="text-[var(--text-light)] mt-2">The user @{username} doesn&apos;t exist or their profile is private.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      {/* ─── Sticky Top Navigation with Section Anchors ─── */}
      <header className="sticky top-0 z-50 h-16 bg-[var(--surface)]/80 backdrop-blur-lg border-b border-[var(--border-light)] flex items-center px-6">
        <div className="max-w-6xl mx-auto w-full flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-pravya-gradient rounded-lg flex items-center justify-center text-white font-bold text-sm">P</div>
            <span className="text-lg font-bold text-[var(--text)]">Pravya</span>
          </div>
          <nav className="hidden md:flex items-center gap-1">
            {[
              { label: 'Skills', anchor: '#skills' },
              { label: 'Experience', anchor: '#experience' },
              ...(extended.github ? [{ label: 'GitHub', anchor: '#github' }] : []),
              ...(extended.case_studies?.length ? [{ label: 'Case Studies', anchor: '#case-studies' }] : []),
              ...(extended.publications?.length ? [{ label: 'Writing', anchor: '#publications' }] : []),
              ...(extended.services?.length ? [{ label: 'Hire Me', anchor: '#services' }] : []),
              { label: 'Contact', anchor: '#contact' },
            ].map(link => (
              <a key={link.anchor} href={link.anchor}
                className="px-3 py-1.5 text-xs font-medium text-[var(--text-secondary)] hover:text-pravya-primary transition-colors rounded-full hover:bg-pravya-gradient-subtle">
                {link.label}
              </a>
            ))}
          </nav>
          <div className="flex gap-2">
            <a href="/login" className="btn-ghost text-sm">Sign In</a>
            <a href="/register" className="btn-primary text-sm">Join Pravya</a>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto p-4 lg:p-6 space-y-8">
        {/* ─── Hero Section ──────────────────────── */}
        <ProfileHero user={initialData} />

        {/* ─── Video Introduction ────────────────── */}
        {extended.video_introduction && (
          <VideoIntroSection
            videoUrl={extended.video_introduction.video_url}
            thumbnailUrl={extended.video_introduction.thumbnail_url}
          />
        )}

        {/* ─── Main Two-Column Layout ────────────── */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* ═══ LEFT COLUMN (2/3) — Main Content ═══ */}
          <div className="lg:col-span-2 space-y-6">
            {initialData.skills?.length > 0 && (
              <div id="skills"><SkillsMatrix skills={initialData.skills} /></div>
            )}
            {extended.case_studies && extended.case_studies.length > 0 && (
              <div id="case-studies"><CaseStudiesSection caseStudies={extended.case_studies} /></div>
            )}
            {extended.github && (
              <div id="github"><GitHubSection data={extended.github} /></div>
            )}
            {initialData.work_experiences?.length > 0 && (
              <div id="experience"><ExperienceTimeline experiences={initialData.work_experiences} /></div>
            )}
            {extended.oss_contributions && extended.oss_contributions.length > 0 && (
              <OSSSection contributions={extended.oss_contributions} />
            )}
            {initialData.portfolio?.length > 0 && (
              <PortfolioGrid projects={initialData.portfolio} />
            )}
            {extended.publications && extended.publications.length > 0 && (
              <div id="publications"><PublicationsSection publications={extended.publications} /></div>
            )}
            {extended.recommendations && extended.recommendations.length > 0 && (
              <RecommendationsSection recommendations={extended.recommendations} />
            )}
          </div>

          {/* ═══ RIGHT COLUMN (1/3) — Sidebar ═══ */}
          <div className="space-y-6">
            <ResumeDownloadButton username={username} />
            <ProfileShareSection username={username} />
            {extended.services && extended.services.length > 0 && (
              <div id="services"><ServicesSection services={extended.services} availability={extended.availability || undefined} /></div>
            )}
            {extended.coding_platforms && extended.coding_platforms.length > 0 && (
              <CodingPlatformsSection platforms={extended.coding_platforms} />
            )}
            {extended.awards && extended.awards.length > 0 && (
              <AwardsSection awards={extended.awards} />
            )}
            {initialData.education?.length > 0 && (
              <EducationSection education={initialData.education} />
            )}
            {initialData.certifications?.length > 0 && (
              <CertificationsSection certifications={initialData.certifications} />
            )}
            {extended.tools && extended.tools.length > 0 && (
              <ToolsSection tools={extended.tools} />
            )}
            {extended.languages && extended.languages.length > 0 && (
              <LanguagesSection languages={extended.languages} />
            )}
            {extended.volunteer && extended.volunteer.length > 0 && (
              <VolunteerSection work={extended.volunteer} />
            )}
            <div id="contact"><ContactFormSection username={username} /></div>
          </div>
        </div>

        {/* ─── Footer ────────────────────────────── */}
        <footer className="text-center py-8 border-t border-[var(--border-light)]">
          <p className="text-xs text-[var(--text-lighter)]">
            Powered by <span className="font-semibold text-pravya-primary">Pravya</span> — Verified Professional Network for Tech
          </p>
          <p className="text-2xs text-[var(--text-lighter)] mt-1">
            Skills blockchain-verified · Profile data self-sovereign · GDPR compliant
          </p>
        </footer>
      </main>
    </div>
  );
}
