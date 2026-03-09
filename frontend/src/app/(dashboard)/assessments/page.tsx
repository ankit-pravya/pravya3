'use client';

import { Award, Clock, TrendingUp, Zap, Target, BarChart3 } from 'lucide-react';
import { useAssessments, useMySkills } from '@/hooks';
import { cn, formatDate, getSkillBadge } from '@/lib/utils';
import { Button, EmptyState } from '@/components/ui';

export default function AssessmentsPage() {
  const { data: assessments, isLoading } = useAssessments();
  const { skills } = useMySkills();

  const totalAssessments = assessments?.length ?? 0;
  const passRate = totalAssessments > 0
    ? Math.round((assessments?.filter(a => a.passed).length ?? 0) / totalAssessments * 100)
    : 0;
  const avgScore = totalAssessments > 0
    ? (assessments?.reduce((sum, a) => sum + a.percentage, 0) ?? 0) / totalAssessments
    : 0;
  const badgesEarned = new Set(assessments?.filter(a => a.badge_earned).map(a => a.badge_earned)).size;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-[var(--text)]">Skills & Assessments</h1>
          <p className="text-sm text-[var(--text-light)] mt-1">Track your verified skills and assessment history</p>
        </div>
        <Button icon={<Zap className="w-4 h-4" />}>Take Assessment</Button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Assessments Taken', value: totalAssessments, icon: Target, color: 'text-pravya-primary' },
          { label: 'Pass Rate', value: `${passRate}%`, icon: TrendingUp, color: 'text-success' },
          { label: 'Avg Score', value: `${avgScore.toFixed(1)}%`, icon: BarChart3, color: 'text-info' },
          { label: 'Badges Earned', value: badgesEarned, icon: Award, color: 'text-warning' },
        ].map(s => (
          <div key={s.label} className="card-static p-4">
            <div className="flex items-center justify-between mb-2">
              <s.icon className={cn('w-5 h-5', s.color)} />
            </div>
            <p className="text-2xl font-bold text-[var(--text)]">{s.value}</p>
            <p className="text-xs text-[var(--text-light)] mt-0.5">{s.label}</p>
          </div>
        ))}
      </div>

      {/* Skills needing assessment */}
      {skills.length > 0 && (
        <div className="card-static p-6">
          <h2 className="text-lg font-semibold text-[var(--text)] mb-4">Recommended Assessments</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {skills
              .filter(s => !s.is_verified || s.score < 7)
              .slice(0, 6)
              .map(skill => {
                const badge = getSkillBadge(skill.score);
                return (
                  <div key={skill.id} className="flex items-center justify-between p-3 rounded-lg border border-[var(--border-light)] hover:border-pravya-primary transition-colors">
                    <div>
                      <p className="font-medium text-sm text-[var(--text)]">{skill.skill_name}</p>
                      <div className="flex items-center gap-2 mt-1">
                        <span className={cn('badge text-2xs py-0.5 px-2', badge.color)}>{badge.label}</span>
                        <span className="text-2xs text-[var(--text-lighter)]">{skill.score}/10</span>
                      </div>
                    </div>
                    <Button size="sm" variant="secondary">Assess</Button>
                  </div>
                );
              })}
          </div>
        </div>
      )}

      {/* Assessment History */}
      <div className="card-static p-6">
        <h2 className="text-lg font-semibold text-[var(--text)] mb-4">Assessment History</h2>

        {isLoading ? (
          <div className="space-y-3">{Array.from({ length: 5 }, (_, i) => <div key={i} className="skeleton h-16" />)}</div>
        ) : !assessments?.length ? (
          <EmptyState
            icon={<Target className="w-12 h-12" />}
            title="No assessments yet"
            description="Take your first skill assessment to get verified scores and badges."
            action={<Button>Browse Assessments</Button>}
          />
        ) : (
          <div className="space-y-2">
            {assessments.map(a => (
              <div key={a.id} className="flex items-center gap-4 p-3 rounded-lg hover:bg-[var(--surface-hover)] transition-colors">
                <div className={cn(
                  'w-10 h-10 rounded-lg flex items-center justify-center',
                  a.passed ? 'bg-success-light text-success' : 'bg-danger-light text-danger',
                )}>
                  {a.passed ? '✓' : '✗'}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-sm text-[var(--text)]">{a.skill_name}</p>
                  <p className="text-xs text-[var(--text-light)]">
                    {a.assessment_type.replace('_', ' ')}
                    {a.duration_seconds && <span> · {Math.round(a.duration_seconds / 60)}min</span>}
                  </p>
                </div>
                <div className="text-right">
                  <p className="font-semibold text-sm text-[var(--text)]">{a.percentage.toFixed(1)}%</p>
                  {a.percentile && (
                    <p className="text-2xs text-[var(--text-lighter)]">Top {a.percentile}%</p>
                  )}
                </div>
                {a.badge_earned && (
                  <span className="badge bg-warning-light text-warning text-2xs">{a.badge_earned}</span>
                )}
                <time className="text-xs text-[var(--text-lighter)]">
                  {a.completed_at ? formatDate(a.completed_at, 'MMM d') : '—'}
                </time>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
