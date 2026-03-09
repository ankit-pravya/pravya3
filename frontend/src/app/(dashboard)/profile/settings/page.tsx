'use client';

import { Shield, Bell, Eye, Database, LogOut, Trash2 } from 'lucide-react';
import { usePrivacySettings } from '@/hooks';
import { Button, Toggle, Select, showToast } from '@/components/ui';
import { useAuthStore } from '@/stores';

export default function SettingsPage() {
  const { settings, isLoading, updateSettings } = usePrivacySettings();
  const { logout } = useAuthStore();

  const handleToggle = async (key: string, value: boolean) => {
    try {
      await updateSettings({ [key]: value });
      showToast('success', 'Setting updated');
    } catch {
      showToast('error', 'Failed to update setting');
    }
  };

  if (isLoading || !settings) {
    return <div className="space-y-6">{Array.from({ length: 3 }, (_, i) => <div key={i} className="skeleton h-48" />)}</div>;
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold text-[var(--text)]">Settings</h1>

      {/* Privacy */}
      <section className="card-static p-6 space-y-5">
        <div className="flex items-center gap-3 border-b border-[var(--border-light)] pb-3">
          <div className="section-icon"><Eye className="w-5 h-5" /></div>
          <div>
            <h2 className="text-lg font-semibold text-[var(--text)]">Privacy & Visibility</h2>
            <p className="text-sm text-[var(--text-light)]">Control who can see your profile information</p>
          </div>
        </div>
        <Toggle label="Show Skill Scores" description="Display your assessment scores on your public profile"
          checked={settings.show_skill_scores} onChange={(v) => handleToggle('show_skill_scores', v)} />
        <Toggle label="Share Learning Progress" description="Show your learning activity and progress to others"
          checked={settings.share_learning_progress} onChange={(v) => handleToggle('share_learning_progress', v)} />
        <Toggle label="Anonymous Peer Reviews" description="Keep your identity hidden when giving peer reviews"
          checked={settings.anonymous_peer_reviews} onChange={(v) => handleToggle('anonymous_peer_reviews', v)} />
      </section>

      {/* Notifications */}
      <section className="card-static p-6 space-y-5">
        <div className="flex items-center gap-3 border-b border-[var(--border-light)] pb-3">
          <div className="section-icon"><Bell className="w-5 h-5" /></div>
          <div>
            <h2 className="text-lg font-semibold text-[var(--text)]">Notifications</h2>
            <p className="text-sm text-[var(--text-light)]">Manage how you receive notifications</p>
          </div>
        </div>
        <Toggle label="Retake Reminders" description="Remind you when skills are due for reassessment"
          checked={settings.enable_retake_reminders} onChange={(v) => handleToggle('enable_retake_reminders', v)} />
        <Toggle label="Daily Practice Challenges" description="Receive daily coding challenges to sharpen skills"
          checked={settings.daily_practice_challenges} onChange={(v) => handleToggle('daily_practice_challenges', v)} />
        <Toggle label="Skill Gap Analysis" description="Weekly reports on skill gaps and learning recommendations"
          checked={settings.skill_gap_analysis_reports} onChange={(v) => handleToggle('skill_gap_analysis_reports', v)} />
        <Toggle label="Learning Path Updates" description="Notifications when new learning resources are available"
          checked={settings.learning_path_updates} onChange={(v) => handleToggle('learning_path_updates', v)} />
      </section>

      {/* Assessment Preferences */}
      <section className="card-static p-6 space-y-5">
        <div className="flex items-center gap-3 border-b border-[var(--border-light)] pb-3">
          <div className="section-icon"><Shield className="w-5 h-5" /></div>
          <div>
            <h2 className="text-lg font-semibold text-[var(--text)]">Assessment Preferences</h2>
            <p className="text-sm text-[var(--text-light)]">Customize your assessment experience</p>
          </div>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Select
            label="Practice Difficulty"
            value={settings.practice_difficulty}
            onChange={async (e) => {
              try {
                await updateSettings({ practice_difficulty: e.target.value });
                showToast('success', 'Difficulty updated');
              } catch { showToast('error', 'Failed'); }
            }}
            options={[
              { value: 'adaptive', label: 'Adaptive (Recommended)' },
              { value: 'easy', label: 'Easy' },
              { value: 'medium', label: 'Medium' },
              { value: 'hard', label: 'Hard' },
            ]}
          />
          <Select
            label="Reminder Timing"
            value={settings.reminder_timing}
            onChange={async (e) => {
              try {
                await updateSettings({ reminder_timing: e.target.value });
                showToast('success', 'Timing updated');
              } catch { showToast('error', 'Failed'); }
            }}
            options={[
              { value: '1_month', label: '1 month before due' },
              { value: '2_weeks', label: '2 weeks before due' },
              { value: '1_week', label: '1 week before due' },
            ]}
          />
        </div>
      </section>

      {/* Data & Account */}
      <section className="card-static p-6 space-y-5">
        <div className="flex items-center gap-3 border-b border-[var(--border-light)] pb-3">
          <div className="section-icon"><Database className="w-5 h-5" /></div>
          <div>
            <h2 className="text-lg font-semibold text-[var(--text)]">Data & Account</h2>
            <p className="text-sm text-[var(--text-light)]">Manage your data and account settings</p>
          </div>
        </div>
        <div className="flex flex-wrap gap-3">
          <Button variant="secondary" icon={<Database className="w-4 h-4" />}>Export My Data (GDPR)</Button>
          <Button variant="secondary" icon={<LogOut className="w-4 h-4" />} onClick={logout}>Log Out All Devices</Button>
          <Button variant="danger" icon={<Trash2 className="w-4 h-4" />}>Delete Account</Button>
        </div>
      </section>
    </div>
  );
}
