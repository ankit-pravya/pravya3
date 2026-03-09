'use client';

import { Bell, Mail, Moon, Search, Menu } from 'lucide-react';
import { useTheme } from 'next-themes';
import { useAuthStore, useUIStore } from '@/stores';
import { getInitials } from '@/lib/utils';

export default function TopNav() {
  const { user } = useAuthStore();
  const { toggleSidebar } = useUIStore();
  const { theme, setTheme } = useTheme();

  return (
    <header className="sticky top-0 z-30 h-16 bg-[var(--surface)] border-b border-[var(--border-light)] flex items-center px-4 lg:px-6 gap-4">
      {/* Mobile hamburger */}
      <button onClick={toggleSidebar} className="lg:hidden p-2 rounded-lg hover:bg-[var(--surface-hover)]">
        <Menu className="w-5 h-5 text-[var(--text-secondary)]" />
      </button>

      {/* Search */}
      <div className="flex-1 max-w-xl">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--text-lighter)]" />
          <input
            type="text"
            placeholder="Search assessments by skill or technology..."
            className="input-field pl-10"
          />
        </div>
      </div>

      {/* Right actions */}
      <div className="flex items-center gap-2">
        {/* Notifications */}
        <button className="relative p-2 rounded-lg hover:bg-[var(--surface-hover)] text-[var(--text-secondary)]">
          <Bell className="w-5 h-5" />
          <span className="notification-dot absolute top-1.5 right-1.5" />
        </button>

        {/* Messages */}
        <button className="p-2 rounded-lg hover:bg-[var(--surface-hover)] text-[var(--text-secondary)]">
          <Mail className="w-5 h-5" />
        </button>

        {/* Theme toggle */}
        <button
          onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
          className="p-2 rounded-lg hover:bg-[var(--surface-hover)] text-[var(--text-secondary)]"
        >
          <Moon className="w-5 h-5" />
        </button>

        {/* User avatar */}
        {user && (
          <button className="flex items-center gap-2 ml-2">
            {user.profile_photo_url ? (
              <img src={user.profile_photo_url} alt={user.full_name} className="w-9 h-9 rounded-full object-cover" />
            ) : (
              <div className="w-9 h-9 rounded-full bg-pravya-gradient flex items-center justify-center text-white text-sm font-semibold">
                {getInitials(user.full_name)}
              </div>
            )}
          </button>
        )}
      </div>
    </header>
  );
}
