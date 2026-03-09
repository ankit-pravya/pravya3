'use client';

import { useState } from 'react';
import { TrendingUp, TrendingDown, Minus, Shield, ExternalLink } from 'lucide-react';
import { cn, getSkillBadge, formatPercentile } from '@/lib/utils';
import type { UserSkill } from '@/types';

interface SkillsMatrixProps {
  skills: UserSkill[];
  isOwner?: boolean;
}

export default function SkillsMatrix({ skills, isOwner = false }: SkillsMatrixProps) {
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const topSkills = skills.slice(0, 8);

  const categories = [
    'all', ...new Set(skills.map(s => s.skill_category).filter(Boolean))
  ];

  const filteredSkills = selectedCategory === 'all'
    ? skills
    : skills.filter(s => s.skill_category === selectedCategory);

  return (
    <div className="card-static p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="section-icon">
            <Shield className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-[var(--text)]">Verified Skills</h2>
            <p className="text-sm text-[var(--text-light)]">{skills.length} skills verified</p>
          </div>
        </div>
        {isOwner && (
          <button className="btn-secondary text-sm">+ Add Skill</button>
        )}
      </div>

      {/* Radar Chart */}
      {topSkills.length >= 3 && (
        <div className="flex justify-center mb-6">
          <RadarChart skills={topSkills} />
        </div>
      )}

      {/* Category filter */}
      <div className="flex gap-2 mb-4 overflow-x-auto pb-2">
        {categories.map(cat => (
          <button
            key={cat}
            onClick={() => setSelectedCategory(cat)}
            className={cn(
              'px-3 py-1.5 rounded-full text-xs font-medium whitespace-nowrap transition-all',
              selectedCategory === cat
                ? 'bg-pravya-gradient text-white'
                : 'bg-[var(--border-light)] text-[var(--text-secondary)] hover:bg-[var(--border)]',
            )}
          >
            {cat === 'all' ? 'All' : cat.replace('_', ' ')}
          </button>
        ))}
      </div>

      {/* Skill cards grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {filteredSkills.map(skill => (
          <SkillCard key={skill.id} skill={skill} isOwner={isOwner} />
        ))}
      </div>
    </div>
  );
}

function SkillCard({ skill, isOwner }: { skill: UserSkill; isOwner: boolean }) {
  const badge = getSkillBadge(skill.score);
  const TrendIcon = skill.trend === 'improving' ? TrendingUp :
    skill.trend === 'declining' ? TrendingDown : Minus;
  const trendColor = skill.trend === 'improving' ? 'text-success' :
    skill.trend === 'declining' ? 'text-danger' : 'text-[var(--text-lighter)]';

  return (
    <div className="flex items-center gap-4 p-3 rounded-lg border border-[var(--border-light)] hover:border-[var(--border)] transition-all group">
      {/* Score circle */}
      <div className="relative w-12 h-12 flex-shrink-0">
        <svg className="w-12 h-12 -rotate-90" viewBox="0 0 36 36">
          <circle cx="18" cy="18" r="14" fill="none" strokeWidth="3" className="stroke-[var(--border-light)]" />
          <circle
            cx="18" cy="18" r="14" fill="none" strokeWidth="3"
            className="stroke-pravya-primary"
            strokeDasharray={`${(skill.score / 10) * 88} 88`}
            strokeLinecap="round"
          />
        </svg>
        <span className="absolute inset-0 flex items-center justify-center text-xs font-bold text-[var(--text)]">
          {skill.score}
        </span>
      </div>

      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <p className="font-medium text-sm text-[var(--text)] truncate">{skill.skill_name}</p>
          {skill.is_verified && <Shield className="w-3.5 h-3.5 text-blue-500 flex-shrink-0" />}
        </div>
        <div className="flex items-center gap-2 mt-0.5">
          <span className={cn('badge text-2xs py-0.5 px-2', badge.color)}>{badge.label}</span>
          {skill.percentile_rank && (
            <span className="text-2xs text-[var(--text-lighter)]">{formatPercentile(skill.percentile_rank)}</span>
          )}
          <TrendIcon className={cn('w-3 h-3', trendColor)} />
        </div>
      </div>

      <div className="text-right flex-shrink-0">
        <p className="text-2xs text-[var(--text-lighter)]">{skill.peer_endorsement_count} endorsements</p>
        {isOwner && (
          <button className="text-2xs text-pravya-primary font-medium mt-1 opacity-0 group-hover:opacity-100 transition-opacity">
            Take Assessment →
          </button>
        )}
      </div>
    </div>
  );
}

function RadarChart({ skills }: { skills: UserSkill[] }) {
  const size = 280;
  const center = size / 2;
  const radius = 110;
  const levels = 5;
  const count = Math.min(skills.length, 8);

  const angleSlice = (Math.PI * 2) / count;

  const getPoint = (angle: number, value: number) => ({
    x: center + Math.cos(angle - Math.PI / 2) * (value / 10) * radius,
    y: center + Math.sin(angle - Math.PI / 2) * (value / 10) * radius,
  });

  const dataPoints = skills.slice(0, count).map((s, i) => getPoint(angleSlice * i, s.score));
  const pathData = dataPoints.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ') + ' Z';

  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
      {/* Background levels */}
      {Array.from({ length: levels }, (_, i) => {
        const r = (radius / levels) * (i + 1);
        const points = Array.from({ length: count }, (_, j) => {
          const x = center + Math.cos(angleSlice * j - Math.PI / 2) * r;
          const y = center + Math.sin(angleSlice * j - Math.PI / 2) * r;
          return `${x},${y}`;
        }).join(' ');
        return <polygon key={i} points={points} fill="none" stroke="var(--border)" strokeWidth="0.5" opacity={0.5} />;
      })}

      {/* Axis lines */}
      {Array.from({ length: count }, (_, i) => {
        const x = center + Math.cos(angleSlice * i - Math.PI / 2) * radius;
        const y = center + Math.sin(angleSlice * i - Math.PI / 2) * radius;
        return <line key={i} x1={center} y1={center} x2={x} y2={y} stroke="var(--border)" strokeWidth="0.5" opacity={0.3} />;
      })}

      {/* Data area */}
      <path d={pathData} fill="rgba(91,95,207,0.15)" stroke="#5B5FCF" strokeWidth="2" />

      {/* Data points */}
      {dataPoints.map((p, i) => (
        <circle key={i} cx={p.x} cy={p.y} r="4" fill="#5B5FCF" stroke="white" strokeWidth="2" />
      ))}

      {/* Labels */}
      {skills.slice(0, count).map((s, i) => {
        const labelRadius = radius + 20;
        const x = center + Math.cos(angleSlice * i - Math.PI / 2) * labelRadius;
        const y = center + Math.sin(angleSlice * i - Math.PI / 2) * labelRadius;
        return (
          <text key={i} x={x} y={y} textAnchor="middle" dominantBaseline="middle"
            className="text-[10px] fill-[var(--text-secondary)]" fontFamily="Inter">
            {s.skill_name?.slice(0, 12)}
          </text>
        );
      })}
    </svg>
  );
}
