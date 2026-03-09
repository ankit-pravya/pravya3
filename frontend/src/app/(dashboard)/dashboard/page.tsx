'use client';

import { BarChart3, Users, Award, TrendingUp } from 'lucide-react';

const stats = [
  { label: 'Profile Views', value: '1,247', change: '+12%', icon: Users, color: 'text-blue-500' },
  { label: 'Skill Score Avg', value: '7.8', change: '+0.3', icon: Award, color: 'text-purple-500' },
  { label: 'Assessments Taken', value: '24', change: '+3', icon: BarChart3, color: 'text-green-500' },
  { label: 'Endorsements', value: '89', change: '+7', icon: TrendingUp, color: 'text-orange-500' },
];

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[var(--text)]">Dashboard</h1>
        <p className="text-sm text-[var(--text-light)] mt-1">Welcome back! Here&apos;s your overview.</p>
      </div>

      {/* Stats grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map(stat => (
          <div key={stat.label} className="card-static p-5">
            <div className="flex items-center justify-between">
              <p className="text-sm text-[var(--text-light)]">{stat.label}</p>
              <stat.icon className={`w-5 h-5 ${stat.color}`} />
            </div>
            <p className="text-2xl font-bold text-[var(--text)] mt-2">{stat.value}</p>
            <p className="text-xs text-success mt-1">{stat.change} this month</p>
          </div>
        ))}
      </div>

      {/* Placeholder sections */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-static p-6">
          <h2 className="text-lg font-semibold text-[var(--text)] mb-4">Skill Progress</h2>
          <div className="h-64 flex items-center justify-center text-[var(--text-lighter)]">
            Chart will appear here
          </div>
        </div>
        <div className="card-static p-6">
          <h2 className="text-lg font-semibold text-[var(--text)] mb-4">Recent Activity</h2>
          <div className="h-64 flex items-center justify-center text-[var(--text-lighter)]">
            Activity feed will appear here
          </div>
        </div>
      </div>
    </div>
  );
}
