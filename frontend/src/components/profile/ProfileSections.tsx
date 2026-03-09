'use client';

import { Briefcase, GraduationCap, Award, FolderGit2, Activity as ActivityIcon, Github, ExternalLink, Plus } from 'lucide-react';
import { cn, formatDate, calculateTenure } from '@/lib/utils';
import type { WorkExperience, EducationEntry, Certification, PortfolioProject, Activity } from '@/types';

/* ─── Experience Timeline ────────────────────── */
export function ExperienceTimeline({ experiences, isOwner = false }: { experiences: WorkExperience[]; isOwner?: boolean }) {
  return (
    <div className="card-static p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="section-icon"><Briefcase className="w-5 h-5" /></div>
          <h2 className="text-lg font-semibold text-[var(--text)]">Work Experience</h2>
        </div>
        {isOwner && <button className="btn-secondary text-sm"><Plus className="w-4 h-4 mr-1" /> Add</button>}
      </div>

      <div className="space-y-6">
        {experiences.map((exp, idx) => (
          <div key={exp.id} className="relative pl-8">
            {/* Timeline line */}
            {idx < experiences.length - 1 && (
              <div className="absolute left-[11px] top-8 bottom-0 w-px bg-[var(--border)]" />
            )}
            {/* Timeline dot */}
            <div className={cn(
              'absolute left-0 top-1 w-6 h-6 rounded-full border-2 flex items-center justify-center',
              exp.is_current ? 'bg-pravya-primary border-pravya-primary' : 'bg-[var(--surface)] border-[var(--border)]',
            )}>
              {exp.is_current && <div className="w-2 h-2 bg-white rounded-full" />}
            </div>

            <div className="flex items-start gap-3">
              {exp.company_logo_url && (
                <img src={exp.company_logo_url} alt={exp.company_name} className="w-10 h-10 rounded-lg object-contain border border-[var(--border-light)]" />
              )}
              <div className="flex-1">
                <h3 className="font-semibold text-[var(--text)]">{exp.job_title}</h3>
                <p className="text-sm text-[var(--text-secondary)]">
                  {exp.company_name}
                  {exp.employment_type && <span className="text-[var(--text-lighter)]"> · {exp.employment_type.replace('_', ' ')}</span>}
                </p>
                <p className="text-xs text-[var(--text-lighter)] mt-0.5">
                  {formatDate(exp.start_date)} – {exp.is_current ? 'Present' : exp.end_date ? formatDate(exp.end_date) : ''}
                  <span className="ml-2">{calculateTenure(exp.start_date, exp.end_date ?? undefined)}</span>
                </p>
                {exp.description && (
                  <p className="text-sm text-[var(--text-secondary)] mt-2 leading-relaxed">{exp.description}</p>
                )}
                {exp.achievements && exp.achievements.length > 0 && (
                  <div className="mt-2 space-y-1">
                    {exp.achievements.map((a, i) => (
                      <p key={i} className="text-xs text-[var(--text-light)]">▹ {a.description}</p>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ─── Education Section ──────────────────────── */
export function EducationSection({ education, isOwner = false }: { education: EducationEntry[]; isOwner?: boolean }) {
  return (
    <div className="card-static p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="section-icon"><GraduationCap className="w-5 h-5" /></div>
          <h2 className="text-lg font-semibold text-[var(--text)]">Education</h2>
        </div>
        {isOwner && <button className="btn-secondary text-sm"><Plus className="w-4 h-4 mr-1" /> Add</button>}
      </div>

      <div className="space-y-4">
        {education.map(edu => (
          <div key={edu.id} className="flex items-start gap-3 p-3 rounded-lg hover:bg-[var(--surface-hover)] transition-colors">
            <div className="w-10 h-10 rounded-lg bg-[var(--border-light)] flex items-center justify-center">
              <GraduationCap className="w-5 h-5 text-[var(--text-lighter)]" />
            </div>
            <div>
              <h3 className="font-medium text-[var(--text)]">{edu.institution_name}</h3>
              {edu.degree && <p className="text-sm text-[var(--text-secondary)]">{edu.degree}{edu.field_of_study ? ` in ${edu.field_of_study}` : ''}</p>}
              <p className="text-xs text-[var(--text-lighter)] mt-0.5">
                {edu.start_date && formatDate(edu.start_date)} – {edu.is_current ? 'Present' : edu.end_date ? formatDate(edu.end_date) : ''}
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ─── Certifications Section ─────────────────── */
export function CertificationsSection({ certifications, isOwner = false }: { certifications: Certification[]; isOwner?: boolean }) {
  return (
    <div className="card-static p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="section-icon"><Award className="w-5 h-5" /></div>
          <h2 className="text-lg font-semibold text-[var(--text)]">Certifications</h2>
        </div>
        {isOwner && <button className="btn-secondary text-sm"><Plus className="w-4 h-4 mr-1" /> Add</button>}
      </div>

      <div className="space-y-3">
        {certifications.map(cert => (
          <div key={cert.id} className="flex items-center justify-between p-3 rounded-lg border border-[var(--border-light)]">
            <div>
              <h3 className="font-medium text-sm text-[var(--text)]">{cert.name}</h3>
              {cert.issuing_organization && <p className="text-xs text-[var(--text-light)]">{cert.issuing_organization}</p>}
              {cert.issue_date && <p className="text-xs text-[var(--text-lighter)] mt-0.5">Issued {formatDate(cert.issue_date)}</p>}
            </div>
            {cert.credential_url && (
              <a href={cert.credential_url} target="_blank" rel="noopener noreferrer" className="btn-ghost text-xs">
                <ExternalLink className="w-3 h-3 mr-1" /> Verify
              </a>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

/* ─── Portfolio Grid ─────────────────────────── */
export function PortfolioGrid({ projects, isOwner = false }: { projects: PortfolioProject[]; isOwner?: boolean }) {
  return (
    <div className="card-static p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="section-icon"><FolderGit2 className="w-5 h-5" /></div>
          <h2 className="text-lg font-semibold text-[var(--text)]">Portfolio</h2>
        </div>
        {isOwner && <button className="btn-secondary text-sm"><Plus className="w-4 h-4 mr-1" /> Add</button>}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {projects.map(project => (
          <div key={project.id} className="card p-4 group cursor-pointer">
            {project.is_featured && (
              <span className="badge bg-warning-light text-warning text-2xs mb-2">Featured</span>
            )}
            <h3 className="font-semibold text-[var(--text)] group-hover:text-pravya-primary transition-colors">{project.title}</h3>
            {project.description && (
              <p className="text-xs text-[var(--text-light)] mt-1 line-clamp-2">{project.description}</p>
            )}
            {project.project_type && (
              <span className="badge bg-[var(--border-light)] text-[var(--text-lighter)] text-2xs mt-2">{project.project_type}</span>
            )}
            <div className="flex items-center gap-3 mt-3">
              {project.github_url && (
                <a href={project.github_url} target="_blank" rel="noopener noreferrer" className="text-[var(--text-lighter)] hover:text-[var(--text)]">
                  <Github className="w-4 h-4" />
                </a>
              )}
              {project.live_url && (
                <a href={project.live_url} target="_blank" rel="noopener noreferrer" className="text-[var(--text-lighter)] hover:text-[var(--text)]">
                  <ExternalLink className="w-4 h-4" />
                </a>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ─── Activity Feed ──────────────────────────── */
export function ActivityFeed({ activities }: { activities: Activity[] }) {
  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'assessment_taken': return '📝';
      case 'review_given': return '✅';
      case 'project_added': return '🚀';
      case 'skill_updated': return '📈';
      case 'badge_earned': return '🏆';
      case 'endorsement_received': return '👍';
      default: return '📌';
    }
  };

  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-6">
        <div className="section-icon"><ActivityIcon className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Recent Activity</h2>
      </div>

      <div className="space-y-3">
        {activities.slice(0, 10).map(activity => (
          <div key={activity.id} className="flex items-start gap-3 p-2 rounded-lg hover:bg-[var(--surface-hover)]">
            <span className="text-lg">{getActivityIcon(activity.activity_type)}</span>
            <div className="flex-1">
              <p className="text-sm text-[var(--text)]">{activity.title}</p>
              {activity.description && (
                <p className="text-xs text-[var(--text-light)] mt-0.5">{activity.description}</p>
              )}
            </div>
            <time className="text-2xs text-[var(--text-lighter)] flex-shrink-0">
              {formatDate(activity.created_at, 'MMM d')}
            </time>
          </div>
        ))}
      </div>
    </div>
  );
}
