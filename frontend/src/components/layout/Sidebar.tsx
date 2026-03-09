'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  LayoutDashboard, User, Award, Briefcase, DollarSign,
  Video, Code2, MessageSquare, Settings, ChevronLeft,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { useUIStore } from '@/stores';

const NAV_SECTIONS = [
  {
    label: 'Main',
    items: [
      { href: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
      { href: '/profile', icon: User, label: 'Profile' },
      { href: '/assessments', icon: Award, label: 'Skills & Assessments', badge: 6 },
      { href: '/jobs', icon: Briefcase, label: 'Jobs', badge: 12 },
    ],
  },
  {
    label: 'Monetization',
    items: [
      { href: '/earnings', icon: DollarSign, label: 'Earnings' },
      { href: '/interviews', icon: Video, label: 'Mock Interviews' },
      { href: '/reviews', icon: Code2, label: 'Code Reviews' },
      { href: '/consulting', icon: MessageSquare, label: 'Consultations' },
    ],
  },
];

export default function Sidebar() {
  const pathname = usePathname();
  const { sidebarCollapsed, setSidebarCollapsed } = useUIStore();

  return (
    <aside
      className={cn(
        'fixed left-0 top-0 h-screen bg-[var(--surface)] border-r border-[var(--border-light)] z-40',
        'transition-all duration-300 flex flex-col',
        sidebarCollapsed ? 'w-[72px]' : 'w-[260px]',
        'hidden lg:flex',
      )}
    >
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 h-16 border-b border-[var(--border-light)]">
        <div className="w-8 h-8 bg-pravya-gradient rounded-lg flex items-center justify-center text-white font-bold text-sm">
          P
        </div>
        {!sidebarCollapsed && (
          <span className="text-lg font-bold text-[var(--text)]">Pravya</span>
        )}
        <button
          onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
          className="ml-auto p-1 rounded hover:bg-[var(--surface-hover)] text-[var(--text-light)]"
        >
          <ChevronLeft className={cn('w-4 h-4 transition-transform', sidebarCollapsed && 'rotate-180')} />
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto py-4 px-3">
        {NAV_SECTIONS.map((section) => (
          <div key={section.label} className="mb-6">
            {!sidebarCollapsed && (
              <p className="text-2xs font-semibold uppercase tracking-wider text-[var(--text-lighter)] px-3 mb-2">
                {section.label}
              </p>
            )}
            {section.items.map((item) => {
              const isActive = pathname?.startsWith(item.href);
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    isActive ? 'sidebar-item-active' : 'sidebar-item',
                    sidebarCollapsed && 'justify-center px-2',
                  )}
                  title={sidebarCollapsed ? item.label : undefined}
                >
                  <Icon className="w-5 h-5 flex-shrink-0" />
                  {!sidebarCollapsed && (
                    <>
                      <span className="flex-1">{item.label}</span>
                      {item.badge && (
                        <span className="badge bg-pravya-primary-light text-pravya-primary text-2xs">
                          {item.badge}
                        </span>
                      )}
                    </>
                  )}
                </Link>
              );
            })}
          </div>
        ))}
      </nav>

      {/* Settings */}
      <div className="border-t border-[var(--border-light)] p-3">
        <Link href="/profile/settings" className="sidebar-item">
          <Settings className="w-5 h-5" />
          {!sidebarCollapsed && <span>Settings</span>}
        </Link>
      </div>
    </aside>
  );
}
