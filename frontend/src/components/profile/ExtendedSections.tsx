'use client';

import { useState } from 'react';
import {
  Github, Star, GitFork, GitPullRequest, BookOpen, Mic, Video, Trophy,
  Quote, Wrench, Globe, Heart, DollarSign, Clock, Calendar, Mail,
  Download, QrCode, ExternalLink, Play, Code2, Terminal, Zap,
  Building2, Users, TrendingUp, Flame, Target, ChevronRight, Send,
  MapPin, Check, Shield, Award, BookMarked, Linkedin, Eye, MessageSquare
} from 'lucide-react';
import { cn, formatDate, timeAgo } from '@/lib/utils';

/* ═══════════════════════════════════════════════════════════
   GITHUB ACTIVITY & CONTRIBUTION HEATMAP
   ═══════════════════════════════════════════════════════════ */

interface GitHubData {
  github_username: string;
  public_repos: number;
  total_stars: number;
  total_forks: number;
  followers: number;
  total_contributions_last_year: number;
  total_prs_merged: number;
  total_issues_opened: number;
  total_code_reviews: number;
  longest_streak_days: number;
  current_streak_days: number;
  top_languages: Record<string, number> | null;
  pinned_repos: Array<{name: string; description: string; stars: number; forks: number; language: string; url: string}> | null;
  contribution_calendar: Record<string, number> | null;
  organizations: Array<{name: string; avatar_url: string}> | null;
}

export function GitHubSection({ data }: { data: GitHubData }) {
  const langColors: Record<string, string> = {
    TypeScript: '#3178C6', JavaScript: '#F7DF1E', Python: '#3776AB', Go: '#00ADD8',
    Rust: '#DEA584', Java: '#B07219', Ruby: '#701516', 'C++': '#F34B7D',
    Kotlin: '#A97BFF', Swift: '#F05138', PHP: '#777BB4', CSS: '#563D7C',
  };

  return (
    <div className="card-static p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="section-icon"><Github className="w-5 h-5" /></div>
          <div>
            <h2 className="text-lg font-semibold text-[var(--text)]">GitHub Activity</h2>
            <a href={`https://github.com/${data.github_username}`} target="_blank" rel="noopener noreferrer" className="text-xs text-pravya-primary hover:underline">@{data.github_username}</a>
          </div>
        </div>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6">
        {[
          { icon: Star, label: 'Stars', value: data.total_stars, color: 'text-yellow-500' },
          { icon: GitPullRequest, label: 'PRs Merged', value: data.total_prs_merged, color: 'text-purple-500' },
          { icon: Flame, label: 'Contributions', value: data.total_contributions_last_year, color: 'text-orange-500' },
          { icon: Users, label: 'Followers', value: data.followers, color: 'text-blue-500' },
        ].map(s => (
          <div key={s.label} className="flex items-center gap-3 p-3 rounded-lg bg-[var(--surface-hover)]">
            <s.icon className={cn('w-5 h-5', s.color)} />
            <div>
              <p className="text-lg font-bold text-[var(--text)]">{s.value.toLocaleString()}</p>
              <p className="text-2xs text-[var(--text-lighter)]">{s.label}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Streak */}
      <div className="flex gap-4 mb-6">
        <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-orange-50 border border-orange-100">
          <Flame className="w-4 h-4 text-orange-500" />
          <div>
            <p className="text-sm font-bold text-orange-700">{data.current_streak_days} days</p>
            <p className="text-2xs text-orange-500">Current streak</p>
          </div>
        </div>
        <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-blue-50 border border-blue-100">
          <Target className="w-4 h-4 text-blue-500" />
          <div>
            <p className="text-sm font-bold text-blue-700">{data.longest_streak_days} days</p>
            <p className="text-2xs text-blue-500">Longest streak</p>
          </div>
        </div>
        <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-green-50 border border-green-100">
          <Eye className="w-4 h-4 text-green-500" />
          <div>
            <p className="text-sm font-bold text-green-700">{data.total_code_reviews}</p>
            <p className="text-2xs text-green-500">Code reviews</p>
          </div>
        </div>
      </div>

      {/* Contribution Heatmap */}
      {data.contribution_calendar && (
        <div className="mb-6">
          <p className="text-xs font-medium text-[var(--text-secondary)] mb-2">Contribution Activity (last year)</p>
          <ContributionHeatmap calendar={data.contribution_calendar} />
        </div>
      )}

      {/* Top Languages */}
      {data.top_languages && Object.keys(data.top_languages).length > 0 && (
        <div className="mb-6">
          <p className="text-xs font-medium text-[var(--text-secondary)] mb-3">Languages</p>
          <div className="flex gap-1 h-3 rounded-full overflow-hidden mb-2">
            {Object.entries(data.top_languages).map(([lang, pct]) => (
              <div key={lang} style={{ width: `${pct}%`, backgroundColor: langColors[lang] || '#6B7280' }} className="min-w-[4px]" />
            ))}
          </div>
          <div className="flex flex-wrap gap-x-4 gap-y-1">
            {Object.entries(data.top_languages).slice(0, 6).map(([lang, pct]) => (
              <div key={lang} className="flex items-center gap-1.5 text-xs text-[var(--text-light)]">
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: langColors[lang] || '#6B7280' }} />
                {lang} <span className="text-[var(--text-lighter)]">{pct}%</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Pinned Repos */}
      {data.pinned_repos && data.pinned_repos.length > 0 && (
        <div>
          <p className="text-xs font-medium text-[var(--text-secondary)] mb-3">Pinned Repositories</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {data.pinned_repos.map(repo => (
              <a key={repo.name} href={repo.url} target="_blank" rel="noopener noreferrer"
                className="p-3 rounded-lg border border-[var(--border-light)] hover:border-pravya-primary transition-colors group">
                <p className="font-medium text-sm text-pravya-primary group-hover:underline">{repo.name}</p>
                {repo.description && <p className="text-xs text-[var(--text-light)] mt-1 line-clamp-2">{repo.description}</p>}
                <div className="flex items-center gap-3 mt-2 text-xs text-[var(--text-lighter)]">
                  {repo.language && (
                    <span className="flex items-center gap-1">
                      <span className="w-2 h-2 rounded-full" style={{ backgroundColor: langColors[repo.language] || '#6B7280' }} />
                      {repo.language}
                    </span>
                  )}
                  <span className="flex items-center gap-1"><Star className="w-3 h-3" />{repo.stars}</span>
                  <span className="flex items-center gap-1"><GitFork className="w-3 h-3" />{repo.forks}</span>
                </div>
              </a>
            ))}
          </div>
        </div>
      )}

      {/* Organizations */}
      {data.organizations && data.organizations.length > 0 && (
        <div className="mt-4 flex items-center gap-2">
          <span className="text-xs text-[var(--text-lighter)]">Member of:</span>
          {data.organizations.map(org => (
            <span key={org.name} className="badge bg-[var(--border-light)] text-[var(--text-secondary)] text-2xs">{org.name}</span>
          ))}
        </div>
      )}
    </div>
  );
}

function ContributionHeatmap({ calendar }: { calendar: Record<string, number> }) {
  const weeks = 52;
  const days = 7;
  const cellSize = 11;
  const cellGap = 2;
  const today = new Date();

  const getColor = (count: number): string => {
    if (count === 0) return 'var(--border-light)';
    if (count <= 2) return '#9BE9A8';
    if (count <= 5) return '#40C463';
    if (count <= 10) return '#30A14E';
    return '#216E39';
  };

  const cells = [];
  for (let w = weeks - 1; w >= 0; w--) {
    for (let d = 0; d < days; d++) {
      const date = new Date(today);
      date.setDate(date.getDate() - (w * 7 + (6 - d)));
      const dateStr = date.toISOString().split('T')[0]!;
      const count = calendar[dateStr] || 0;
      cells.push(
        <rect key={dateStr} x={(weeks - 1 - w) * (cellSize + cellGap)} y={d * (cellSize + cellGap)} width={cellSize} height={cellSize}
          rx={2} fill={getColor(count)}>
          <title>{dateStr}: {count} contributions</title>
        </rect>
      );
    }
  }

  return (
    <div className="overflow-x-auto">
      <svg width={weeks * (cellSize + cellGap)} height={days * (cellSize + cellGap)} className="block">
        {cells}
      </svg>
    </div>
  );
}


/* ═══════════════════════════════════════════════════════════
   PUBLICATIONS & SPEAKING
   ═══════════════════════════════════════════════════════════ */

interface PublicationData {
  id: string; publication_type: string; title: string; description?: string; url?: string;
  publication_name?: string; cover_image_url?: string; slides_url?: string; video_url?: string;
  published_date?: string; tags?: string[]; view_count: number; is_featured: boolean;
}

export function PublicationsSection({ publications, isOwner = false }: { publications: PublicationData[]; isOwner?: boolean }) {
  const [filter, setFilter] = useState('all');
  const types = ['all', ...new Set(publications.map(p => p.publication_type))];
  const filtered = filter === 'all' ? publications : publications.filter(p => p.publication_type === filter);

  const typeIcons: Record<string, React.ElementType> = {
    blog_post: BookOpen, article: BookMarked, conference_talk: Mic, workshop: Users,
    podcast: Mic, video_tutorial: Video, book: BookOpen, research_paper: BookMarked,
  };
  const typeLabels: Record<string, string> = {
    blog_post: 'Blog', article: 'Article', conference_talk: 'Talk', workshop: 'Workshop',
    podcast: 'Podcast', video_tutorial: 'Tutorial', book: 'Book', research_paper: 'Paper',
  };

  return (
    <div className="card-static p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="section-icon"><BookOpen className="w-5 h-5" /></div>
          <div>
            <h2 className="text-lg font-semibold text-[var(--text)]">Publications & Speaking</h2>
            <p className="text-sm text-[var(--text-light)]">{publications.length} publications</p>
          </div>
        </div>
      </div>

      {/* Filter tabs */}
      <div className="flex gap-2 mb-4 overflow-x-auto pb-2">
        {types.map(t => (
          <button key={t} onClick={() => setFilter(t)} className={cn('px-3 py-1.5 rounded-full text-xs font-medium whitespace-nowrap transition-all', filter === t ? 'bg-pravya-gradient text-white' : 'bg-[var(--border-light)] text-[var(--text-secondary)]')}>
            {t === 'all' ? 'All' : typeLabels[t] || t}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {filtered.map(pub => {
          const Icon = typeIcons[pub.publication_type] || BookOpen;
          return (
            <a key={pub.id} href={pub.url || '#'} target="_blank" rel="noopener noreferrer"
              className="flex gap-4 p-4 rounded-lg border border-[var(--border-light)] hover:border-pravya-primary transition-all group">
              {pub.cover_image_url ? (
                <img src={pub.cover_image_url} alt="" className="w-20 h-14 rounded-lg object-cover flex-shrink-0" />
              ) : (
                <div className="w-20 h-14 rounded-lg bg-pravya-gradient-subtle flex items-center justify-center flex-shrink-0">
                  <Icon className="w-6 h-6 text-pravya-primary" />
                </div>
              )}
              <div className="flex-1 min-w-0">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    {pub.is_featured && <span className="badge bg-warning-light text-warning text-2xs mb-1">Featured</span>}
                    <h3 className="font-medium text-sm text-[var(--text)] group-hover:text-pravya-primary transition-colors line-clamp-1">{pub.title}</h3>
                  </div>
                  <ExternalLink className="w-4 h-4 text-[var(--text-lighter)] flex-shrink-0 opacity-0 group-hover:opacity-100 transition-opacity" />
                </div>
                <div className="flex items-center gap-3 mt-1 text-xs text-[var(--text-lighter)]">
                  <span className="badge bg-[var(--border-light)] text-[var(--text-light)] text-2xs py-0.5 px-2">{typeLabels[pub.publication_type] || pub.publication_type}</span>
                  {pub.publication_name && <span>{pub.publication_name}</span>}
                  {pub.published_date && <span>{formatDate(pub.published_date, 'MMM yyyy')}</span>}
                </div>
                {pub.tags && pub.tags.length > 0 && (
                  <div className="flex gap-1 mt-2">
                    {pub.tags.slice(0, 4).map(tag => (
                      <span key={tag} className="text-2xs px-1.5 py-0.5 rounded bg-[var(--border-light)] text-[var(--text-lighter)]">{tag}</span>
                    ))}
                  </div>
                )}
              </div>
              <div className="flex gap-2 flex-shrink-0">
                {pub.slides_url && <a href={pub.slides_url} className="btn-ghost text-2xs p-1" title="Slides"><BookOpen className="w-3.5 h-3.5" /></a>}
                {pub.video_url && <a href={pub.video_url} className="btn-ghost text-2xs p-1" title="Video"><Play className="w-3.5 h-3.5" /></a>}
              </div>
            </a>
          );
        })}
      </div>
    </div>
  );
}


/* ═══════════════════════════════════════════════════════════
   AWARDS & ACHIEVEMENTS
   ═══════════════════════════════════════════════════════════ */

export function AwardsSection({ awards }: { awards: Array<{id: string; title: string; issuer?: string; category: string; description?: string; date_received?: string; is_featured: boolean}> }) {
  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-6">
        <div className="section-icon"><Trophy className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Awards & Achievements</h2>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {awards.map(a => (
          <div key={a.id} className={cn('p-4 rounded-lg border transition-all', a.is_featured ? 'border-warning bg-warning-light/30' : 'border-[var(--border-light)]')}>
            <div className="flex items-start gap-3">
              <div className="w-10 h-10 rounded-lg bg-warning-light flex items-center justify-center flex-shrink-0">
                <Trophy className="w-5 h-5 text-warning" />
              </div>
              <div>
                <h3 className="font-medium text-sm text-[var(--text)]">{a.title}</h3>
                {a.issuer && <p className="text-xs text-[var(--text-secondary)]">{a.issuer}</p>}
                {a.date_received && <p className="text-2xs text-[var(--text-lighter)] mt-0.5">{formatDate(a.date_received, 'MMM yyyy')}</p>}
                {a.description && <p className="text-xs text-[var(--text-light)] mt-2">{a.description}</p>}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}


/* ═══════════════════════════════════════════════════════════
   RECOMMENDATIONS / TESTIMONIALS
   ═══════════════════════════════════════════════════════════ */

interface RecommendationData {
  recommender_name: string; recommender_title?: string; recommender_company?: string;
  recommender_photo_url?: string; recommender_linkedin_url?: string;
  relationship_context?: string; content: string; skills_highlighted?: string[];
  is_verified: boolean; is_featured: boolean;
}

export function RecommendationsSection({ recommendations }: { recommendations: RecommendationData[] }) {
  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-6">
        <div className="section-icon"><Quote className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Recommendations</h2>
      </div>
      <div className="space-y-4">
        {recommendations.map((rec, idx) => (
          <div key={idx} className={cn('p-5 rounded-xl border relative', rec.is_featured ? 'border-pravya-primary bg-pravya-gradient-subtle' : 'border-[var(--border-light)]')}>
            <Quote className="absolute top-4 right-4 w-8 h-8 text-pravya-primary/10" />
            <p className="text-sm text-[var(--text-secondary)] leading-relaxed italic">&ldquo;{rec.content}&rdquo;</p>
            <div className="flex items-center gap-3 mt-4">
              {rec.recommender_photo_url ? (
                <img src={rec.recommender_photo_url} alt="" className="w-10 h-10 rounded-full object-cover" />
              ) : (
                <div className="w-10 h-10 rounded-full bg-pravya-gradient flex items-center justify-center text-white text-sm font-semibold">
                  {rec.recommender_name.charAt(0)}
                </div>
              )}
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <p className="font-medium text-sm text-[var(--text)]">{rec.recommender_name}</p>
                  {rec.is_verified && <Shield className="w-3.5 h-3.5 text-blue-500" />}
                  {rec.recommender_linkedin_url && (
                    <a href={rec.recommender_linkedin_url} target="_blank" rel="noopener noreferrer"><Linkedin className="w-3.5 h-3.5 text-[var(--text-lighter)]" /></a>
                  )}
                </div>
                <p className="text-xs text-[var(--text-light)]">
                  {rec.recommender_title}{rec.recommender_company ? ` at ${rec.recommender_company}` : ''}
                </p>
                {rec.relationship_context && (
                  <p className="text-2xs text-[var(--text-lighter)] mt-0.5">{rec.relationship_context}</p>
                )}
              </div>
            </div>
            {rec.skills_highlighted && rec.skills_highlighted.length > 0 && (
              <div className="flex gap-1 mt-3 flex-wrap">
                {rec.skills_highlighted.map(s => (
                  <span key={s} className="text-2xs px-2 py-0.5 rounded-full bg-pravya-primary-light text-pravya-primary">{s}</span>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}


/* ═══════════════════════════════════════════════════════════
   CODING PLATFORM STATS
   ═══════════════════════════════════════════════════════════ */

export function CodingPlatformsSection({ platforms }: { platforms: Array<{platform: string; username: string; profile_url?: string; rating?: number; rank?: string; problems_solved: number; contests_participated: number; global_ranking?: number}> }) {
  const platformColors: Record<string, string> = {
    leetcode: 'bg-yellow-100 text-yellow-700', hackerrank: 'bg-green-100 text-green-700',
    codeforces: 'bg-blue-100 text-blue-700', codechef: 'bg-orange-100 text-orange-700',
    kaggle: 'bg-cyan-100 text-cyan-700',
  };
  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-6">
        <div className="section-icon"><Code2 className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Competitive Programming</h2>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {platforms.map(p => (
          <a key={p.platform} href={p.profile_url || '#'} target="_blank" rel="noopener noreferrer"
            className="flex items-center gap-4 p-4 rounded-lg border border-[var(--border-light)] hover:border-pravya-primary transition-all">
            <div className={cn('badge text-xs font-bold py-1.5 px-3', platformColors[p.platform] || 'bg-gray-100 text-gray-700')}>
              {p.platform}
            </div>
            <div className="flex-1 min-w-0">
              <p className="font-medium text-sm text-[var(--text)]">@{p.username}</p>
              <div className="flex gap-3 mt-1 text-xs text-[var(--text-lighter)]">
                {p.rating && <span>Rating: <strong className="text-[var(--text)]">{p.rating}</strong></span>}
                {p.rank && <span>{p.rank}</span>}
                <span>{p.problems_solved} solved</span>
              </div>
            </div>
          </a>
        ))}
      </div>
    </div>
  );
}


/* ═══════════════════════════════════════════════════════════
   DEVELOPER TOOLS & STACK
   ═══════════════════════════════════════════════════════════ */

export function ToolsSection({ tools }: { tools: Array<{name: string; category: string; icon_url?: string; description?: string; years_used?: number; is_primary: boolean}> }) {
  const grouped = tools.reduce<Record<string, typeof tools>>((acc, t) => {
    const cat = t.category;
    if (!acc[cat]) acc[cat] = [];
    acc[cat]!.push(t);
    return acc;
  }, {});

  const catLabels: Record<string, string> = {
    editor: 'Editors & IDEs', terminal: 'Terminal', browser: 'Browsers', design: 'Design',
    productivity: 'Productivity', devops: 'DevOps', testing: 'Testing', ai: 'AI Tools',
    database_tool: 'Database', monitoring: 'Monitoring', communication: 'Communication', other: 'Other',
  };

  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-6">
        <div className="section-icon"><Wrench className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Developer Toolbox</h2>
      </div>
      <div className="space-y-5">
        {Object.entries(grouped).map(([cat, items]) => (
          <div key={cat}>
            <p className="text-xs font-semibold uppercase tracking-wider text-[var(--text-lighter)] mb-2">{catLabels[cat] || cat}</p>
            <div className="flex flex-wrap gap-2">
              {items.map(t => (
                <div key={t.name} className={cn('flex items-center gap-2 px-3 py-2 rounded-lg border text-sm transition-all', t.is_primary ? 'border-pravya-primary bg-pravya-gradient-subtle font-medium text-pravya-primary' : 'border-[var(--border-light)] text-[var(--text-secondary)] hover:border-[var(--border)]')}>
                  {t.icon_url && <img src={t.icon_url} alt="" className="w-4 h-4" />}
                  <span>{t.name}</span>
                  {t.years_used && <span className="text-2xs text-[var(--text-lighter)]">{t.years_used}yr</span>}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}


/* ═══════════════════════════════════════════════════════════
   SERVICES / RATE CARD
   ═══════════════════════════════════════════════════════════ */

export function ServicesSection({ services, availability }: { services: Array<{service_name: string; description?: string; rate_amount?: number; rate_currency: string; rate_type: string; avg_rating?: number; total_sessions: number; response_time_hours?: number}>; availability?: {booking_url?: string; is_accepting_clients: boolean; intro_message?: string; timezone?: string} }) {
  return (
    <div className="card-static p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="section-icon"><DollarSign className="w-5 h-5" /></div>
          <div>
            <h2 className="text-lg font-semibold text-[var(--text)]">Available Services</h2>
            {availability?.is_accepting_clients && (
              <p className="text-xs text-success flex items-center gap-1"><span className="w-2 h-2 bg-success rounded-full animate-pulse" /> Accepting new clients</p>
            )}
          </div>
        </div>
        {availability?.booking_url && (
          <a href={availability.booking_url} target="_blank" rel="noopener noreferrer" className="btn-primary text-sm">
            <Calendar className="w-4 h-4 mr-2" /> Book a Session
          </a>
        )}
      </div>

      {availability?.intro_message && (
        <p className="text-sm text-[var(--text-secondary)] mb-4 p-3 bg-pravya-gradient-subtle rounded-lg">{availability.intro_message}</p>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {services.map(s => (
          <div key={s.service_name} className="p-4 rounded-lg border border-[var(--border-light)] hover:border-pravya-primary transition-all">
            <h3 className="font-semibold text-sm text-[var(--text)]">{s.service_name}</h3>
            {s.description && <p className="text-xs text-[var(--text-light)] mt-1">{s.description}</p>}
            <div className="flex items-center justify-between mt-3">
              {s.rate_amount ? (
                <p className="text-lg font-bold text-[var(--text)]">
                  <span className="text-sm text-[var(--text-lighter)]">{s.rate_currency}</span> {s.rate_amount}
                  <span className="text-xs text-[var(--text-lighter)] font-normal">/{s.rate_type}</span>
                </p>
              ) : (
                <p className="text-sm text-[var(--text-lighter)]">Contact for pricing</p>
              )}
              <div className="text-right text-2xs text-[var(--text-lighter)]">
                {s.avg_rating && <p>⭐ {s.avg_rating}/5</p>}
                <p>{s.total_sessions} sessions</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}


/* ═══════════════════════════════════════════════════════════
   CASE STUDIES
   ═══════════════════════════════════════════════════════════ */

interface CaseStudyData {
  title: string; subtitle?: string; client_name?: string; cover_image_url?: string;
  challenge?: string; solution?: string; results?: string;
  technologies_used?: string[]; metrics?: Array<{label: string; value: string}>;
  timeline_weeks?: number; team_size?: number; role_description?: string;
  live_url?: string; github_url?: string; is_featured: boolean;
}

export function CaseStudiesSection({ caseStudies }: { caseStudies: CaseStudyData[] }) {
  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-6">
        <div className="section-icon"><Zap className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Case Studies</h2>
      </div>
      <div className="space-y-6">
        {caseStudies.map((cs, idx) => (
          <div key={idx} className="rounded-xl border border-[var(--border-light)] overflow-hidden">
            {cs.cover_image_url && <img src={cs.cover_image_url} alt="" className="w-full h-48 object-cover" />}
            <div className="p-5">
              <div className="flex items-start justify-between">
                <div>
                  {cs.is_featured && <span className="badge bg-warning-light text-warning text-2xs mb-2">Featured</span>}
                  <h3 className="text-lg font-bold text-[var(--text)]">{cs.title}</h3>
                  {cs.subtitle && <p className="text-sm text-[var(--text-secondary)] mt-0.5">{cs.subtitle}</p>}
                  {cs.client_name && <p className="text-xs text-[var(--text-lighter)] mt-1 flex items-center gap-1"><Building2 className="w-3 h-3" /> {cs.client_name}</p>}
                </div>
                <div className="flex gap-2">
                  {cs.live_url && <a href={cs.live_url} className="btn-ghost text-xs"><ExternalLink className="w-3 h-3" /></a>}
                  {cs.github_url && <a href={cs.github_url} className="btn-ghost text-xs"><Github className="w-3 h-3" /></a>}
                </div>
              </div>

              {/* Metrics */}
              {cs.metrics && cs.metrics.length > 0 && (
                <div className="flex gap-4 mt-4 py-3 border-y border-[var(--border-light)]">
                  {cs.metrics.map(m => (
                    <div key={m.label} className="text-center">
                      <p className="text-xl font-bold text-pravya-primary">{m.value}</p>
                      <p className="text-2xs text-[var(--text-lighter)]">{m.label}</p>
                    </div>
                  ))}
                  {cs.timeline_weeks && <div className="text-center"><p className="text-xl font-bold text-[var(--text)]">{cs.timeline_weeks}w</p><p className="text-2xs text-[var(--text-lighter)]">Timeline</p></div>}
                  {cs.team_size && <div className="text-center"><p className="text-xl font-bold text-[var(--text)]">{cs.team_size}</p><p className="text-2xs text-[var(--text-lighter)]">Team size</p></div>}
                </div>
              )}

              {/* Challenge / Solution / Results */}
              <div className="mt-4 space-y-3">
                {cs.challenge && <div><p className="text-xs font-semibold text-danger uppercase tracking-wider mb-1">Challenge</p><p className="text-sm text-[var(--text-secondary)]">{cs.challenge}</p></div>}
                {cs.solution && <div><p className="text-xs font-semibold text-pravya-primary uppercase tracking-wider mb-1">Solution</p><p className="text-sm text-[var(--text-secondary)]">{cs.solution}</p></div>}
                {cs.results && <div><p className="text-xs font-semibold text-success uppercase tracking-wider mb-1">Results</p><p className="text-sm text-[var(--text-secondary)]">{cs.results}</p></div>}
              </div>

              {cs.technologies_used && cs.technologies_used.length > 0 && (
                <div className="flex flex-wrap gap-1.5 mt-4">
                  {cs.technologies_used.map(t => (
                    <span key={t} className="text-2xs px-2 py-1 rounded-full bg-[var(--border-light)] text-[var(--text-secondary)]">{t}</span>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}


/* ═══════════════════════════════════════════════════════════
   OPEN SOURCE CONTRIBUTIONS
   ═══════════════════════════════════════════════════════════ */

export function OSSSection({ contributions }: { contributions: Array<{repo_name: string; repo_owner: string; repo_url: string; contribution_type: string; description?: string; prs_merged: number; issues_resolved: number; repo_stars: number; role?: string; is_featured: boolean}> }) {
  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-6">
        <div className="section-icon"><Heart className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Open Source Contributions</h2>
      </div>
      <div className="space-y-3">
        {contributions.map(c => (
          <a key={c.repo_name} href={c.repo_url} target="_blank" rel="noopener noreferrer"
            className="flex items-center gap-4 p-3 rounded-lg border border-[var(--border-light)] hover:border-pravya-primary transition-all group">
            <div className={cn('w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0', c.contribution_type === 'maintainer' ? 'bg-purple-100 text-purple-600' : 'bg-blue-100 text-blue-600')}>
              <Github className="w-5 h-5" />
            </div>
            <div className="flex-1 min-w-0">
              <p className="font-medium text-sm text-[var(--text)] group-hover:text-pravya-primary transition-colors">{c.repo_owner}/{c.repo_name}</p>
              {c.description && <p className="text-xs text-[var(--text-light)] mt-0.5 line-clamp-1">{c.description}</p>}
              <div className="flex gap-3 mt-1 text-xs text-[var(--text-lighter)]">
                {c.role && <span className="badge text-2xs bg-purple-100 text-purple-600">{c.role}</span>}
                <span>⭐ {c.repo_stars}</span>
                <span>{c.prs_merged} PRs</span>
                <span>{c.issues_resolved} issues</span>
              </div>
            </div>
          </a>
        ))}
      </div>
    </div>
  );
}


/* ═══════════════════════════════════════════════════════════
   LANGUAGES, VOLUNTEER, VIDEO INTRO, CONTACT FORM
   ═══════════════════════════════════════════════════════════ */

export function LanguagesSection({ languages }: { languages: Array<{language: string; proficiency: string}> }) {
  const colors: Record<string, string> = { native: 'bg-green-500', fluent: 'bg-blue-500', advanced: 'bg-purple-500', intermediate: 'bg-yellow-500', basic: 'bg-gray-400' };
  const widths: Record<string, string> = { native: 'w-full', fluent: 'w-[85%]', advanced: 'w-[70%]', intermediate: 'w-[50%]', basic: 'w-[30%]' };
  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="section-icon"><Globe className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Languages</h2>
      </div>
      <div className="space-y-3">
        {languages.map(l => (
          <div key={l.language}>
            <div className="flex justify-between mb-1">
              <span className="text-sm text-[var(--text)]">{l.language}</span>
              <span className="text-xs text-[var(--text-lighter)] capitalize">{l.proficiency}</span>
            </div>
            <div className="h-1.5 bg-[var(--border-light)] rounded-full overflow-hidden">
              <div className={cn('h-full rounded-full', colors[l.proficiency] || 'bg-gray-400', widths[l.proficiency] || 'w-1/2')} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function VolunteerSection({ work }: { work: Array<{organization: string; role: string; description?: string; start_date?: string; end_date?: string; is_current: boolean}> }) {
  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="section-icon"><Heart className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Community & Volunteering</h2>
      </div>
      <div className="space-y-3">
        {work.map((v, idx) => (
          <div key={idx} className="p-3 rounded-lg border border-[var(--border-light)]">
            <p className="font-medium text-sm text-[var(--text)]">{v.role}</p>
            <p className="text-xs text-[var(--text-secondary)]">{v.organization}</p>
            {v.description && <p className="text-xs text-[var(--text-light)] mt-1">{v.description}</p>}
          </div>
        ))}
      </div>
    </div>
  );
}

export function VideoIntroSection({ videoUrl, thumbnailUrl }: { videoUrl: string; thumbnailUrl?: string }) {
  const [playing, setPlaying] = useState(false);
  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="section-icon"><Video className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Video Introduction</h2>
      </div>
      <div className="relative rounded-xl overflow-hidden aspect-video bg-black">
        {playing ? (
          <iframe src={videoUrl} className="w-full h-full" allowFullScreen allow="autoplay" />
        ) : (
          <div className="w-full h-full flex items-center justify-center cursor-pointer group" onClick={() => setPlaying(true)}>
            {thumbnailUrl && <img src={thumbnailUrl} alt="" className="absolute inset-0 w-full h-full object-cover" />}
            <div className="absolute inset-0 bg-black/30 group-hover:bg-black/40 transition-colors" />
            <div className="relative w-16 h-16 bg-white/90 rounded-full flex items-center justify-center shadow-lg group-hover:scale-110 transition-transform">
              <Play className="w-7 h-7 text-pravya-primary ml-1" />
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export function ContactFormSection({ username }: { username: string }) {
  const [sent, setSent] = useState(false);
  const [sending, setSending] = useState(false);
  const [form, setForm] = useState({ sender_name: '', sender_email: '', sender_company: '', inquiry_type: 'hiring', subject: '', message: '' });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSending(true);
    try {
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/contact/${username}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(form),
      });
      if (res.ok) setSent(true);
    } catch { /* */ } finally { setSending(false); }
  };

  if (sent) {
    return (
      <div className="card-static p-6 text-center">
        <div className="w-16 h-16 bg-success-light rounded-full flex items-center justify-center mx-auto mb-4"><Check className="w-8 h-8 text-success" /></div>
        <h3 className="text-lg font-semibold text-[var(--text)]">Message Sent!</h3>
        <p className="text-sm text-[var(--text-light)] mt-1">They&apos;ll get back to you soon.</p>
      </div>
    );
  }

  return (
    <div className="card-static p-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="section-icon"><Mail className="w-5 h-5" /></div>
        <h2 className="text-lg font-semibold text-[var(--text)]">Get in Touch</h2>
      </div>
      <form onSubmit={handleSubmit} className="space-y-3">
        <div className="grid grid-cols-2 gap-3">
          <input className="input-field" placeholder="Your name" required value={form.sender_name} onChange={e => setForm(f => ({...f, sender_name: e.target.value}))} />
          <input className="input-field" type="email" placeholder="Email" required value={form.sender_email} onChange={e => setForm(f => ({...f, sender_email: e.target.value}))} />
        </div>
        <input className="input-field" placeholder="Company (optional)" value={form.sender_company} onChange={e => setForm(f => ({...f, sender_company: e.target.value}))} />
        <select className="input-field" value={form.inquiry_type} onChange={e => setForm(f => ({...f, inquiry_type: e.target.value}))}>
          <option value="hiring">Hiring / Recruitment</option>
          <option value="consulting">Consulting</option>
          <option value="collaboration">Collaboration</option>
          <option value="speaking">Speaking Invitation</option>
          <option value="other">Other</option>
        </select>
        <input className="input-field" placeholder="Subject" required value={form.subject} onChange={e => setForm(f => ({...f, subject: e.target.value}))} />
        <textarea className="input-field resize-none h-24" placeholder="Your message (min 20 chars)" required minLength={20} value={form.message} onChange={e => setForm(f => ({...f, message: e.target.value}))} />
        <button type="submit" disabled={sending} className="btn-primary w-full">
          <Send className="w-4 h-4 mr-2" /> {sending ? 'Sending...' : 'Send Message'}
        </button>
      </form>
    </div>
  );
}

export function ResumeDownloadButton({ username }: { username: string }) {
  return (
    <div className="card-static p-4 flex items-center justify-between">
      <div className="flex items-center gap-3">
        <Download className="w-5 h-5 text-pravya-primary" />
        <div>
          <p className="font-medium text-sm text-[var(--text)]">Download Resume</p>
          <p className="text-2xs text-[var(--text-lighter)]">PDF version of this profile</p>
        </div>
      </div>
      <button className="btn-primary text-sm"><Download className="w-4 h-4 mr-1" /> PDF</button>
    </div>
  );
}

export function ProfileShareSection({ username }: { username: string }) {
  const url = `https://pravya.com/u/${username}`;
  const [copied, setCopied] = useState(false);
  const copy = () => { navigator.clipboard.writeText(url); setCopied(true); setTimeout(() => setCopied(false), 2000); };

  return (
    <div className="card-static p-4">
      <p className="text-xs font-semibold text-[var(--text-secondary)] mb-2">Share this profile</p>
      <div className="flex items-center gap-2">
        <input className="input-field text-xs flex-1" value={url} readOnly />
        <button onClick={copy} className="btn-secondary text-xs whitespace-nowrap">
          {copied ? <Check className="w-3 h-3 mr-1" /> : <QrCode className="w-3 h-3 mr-1" />}
          {copied ? 'Copied!' : 'Copy'}
        </button>
      </div>
    </div>
  );
}
