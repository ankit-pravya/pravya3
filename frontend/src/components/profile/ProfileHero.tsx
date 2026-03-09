'use client';

import { BadgeCheck, MapPin, Briefcase, MessageSquare, UserPlus, Share2, Award } from 'lucide-react';
import { cn, getInitials } from '@/lib/utils';
import type { User } from '@/types';

interface ProfileHeroProps {
  user: User;
  isOwner?: boolean;
}

export default function ProfileHero({ user, isOwner = false }: ProfileHeroProps) {
  const completenessColor = user.profile_completeness >= 80 ? 'text-success' :
    user.profile_completeness >= 50 ? 'text-warning' : 'text-danger';

  return (
    <div className="card-static overflow-hidden">
      {/* Banner */}
      <div className="h-48 bg-pravya-gradient relative">
        {user.banner_image_url && (
          <img src={user.banner_image_url} alt="Banner" className="w-full h-full object-cover" />
        )}
        {isOwner && (
          <button className="absolute bottom-3 right-3 btn-ghost bg-white/20 backdrop-blur-sm text-white text-xs">
            Edit Cover
          </button>
        )}
      </div>

      {/* Profile info */}
      <div className="px-6 pb-6">
        {/* Avatar */}
        <div className="relative -mt-16 mb-4">
          <div className="w-32 h-32 rounded-full border-4 border-[var(--surface)] overflow-hidden bg-pravya-gradient shadow-lg">
            {user.profile_photo_url ? (
              <img src={user.profile_photo_url} alt={user.full_name} className="w-full h-full object-cover" />
            ) : (
              <div className="w-full h-full flex items-center justify-center text-white text-3xl font-bold">
                {getInitials(user.full_name)}
              </div>
            )}
          </div>
          {user.is_verified && (
            <div className="absolute bottom-1 right-1 w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center border-2 border-white">
              <BadgeCheck className="w-5 h-5 text-white" />
            </div>
          )}
        </div>

        <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4">
          <div className="flex-1">
            {/* Name & title */}
            <div className="flex items-center gap-2 flex-wrap">
              <h1 className="text-2xl font-bold text-[var(--text)]">{user.full_name}</h1>
              {user.pronouns && (
                <span className="text-sm text-[var(--text-lighter)]">({user.pronouns})</span>
              )}
            </div>
            {user.professional_title && (
              <p className="text-lg text-[var(--text-secondary)] mt-0.5">{user.professional_title}</p>
            )}

            {/* Location & company */}
            <div className="flex items-center gap-4 mt-2 text-sm text-[var(--text-light)]">
              {user.current_company && (
                <span className="flex items-center gap-1">
                  <Briefcase className="w-4 h-4" /> {user.current_company}
                </span>
              )}
              {user.location && (
                <span className="flex items-center gap-1">
                  <MapPin className="w-4 h-4" /> {user.location}
                </span>
              )}
              {user.remote_preference && (
                <span className={cn(
                  'badge',
                  user.remote_preference === 'remote' ? 'bg-green-100 text-green-700' :
                  user.remote_preference === 'hybrid' ? 'bg-blue-100 text-blue-700' :
                  'bg-gray-100 text-gray-600',
                )}>
                  {user.remote_preference}
                </span>
              )}
            </div>

            {/* Status badges */}
            <div className="flex items-center gap-2 mt-3 flex-wrap">
              {user.is_open_to_work && (
                <span className="badge bg-success-light text-success">Open to Work</span>
              )}
              {user.is_hiring && (
                <span className="badge bg-info-light text-info">Hiring</span>
              )}
              {user.is_open_to_collab && (
                <span className="badge bg-purple-100 text-purple-700">Open to Collaboration</span>
              )}
            </div>

            {/* Bio */}
            {user.bio && (
              <p className="text-sm text-[var(--text-secondary)] mt-4 max-w-2xl leading-relaxed">
                {user.bio}
              </p>
            )}
          </div>

          {/* Actions & completeness */}
          <div className="flex flex-col items-end gap-3">
            {/* Completeness ring */}
            {isOwner && (
              <div className="flex items-center gap-2">
                <div className="relative w-12 h-12">
                  <svg className="w-12 h-12 -rotate-90" viewBox="0 0 36 36">
                    <circle cx="18" cy="18" r="14" fill="none" strokeWidth="3" className="stroke-[var(--border-light)]" />
                    <circle
                      cx="18" cy="18" r="14" fill="none" strokeWidth="3"
                      className={cn('stroke-current', completenessColor)}
                      strokeDasharray={`${(user.profile_completeness / 100) * 88} 88`}
                      strokeLinecap="round"
                    />
                  </svg>
                  <span className={cn('absolute inset-0 flex items-center justify-center text-xs font-semibold', completenessColor)}>
                    {user.profile_completeness}%
                  </span>
                </div>
                <span className="text-xs text-[var(--text-lighter)]">Profile<br/>Complete</span>
              </div>
            )}

            {/* Action buttons */}
            <div className="flex items-center gap-2">
              {!isOwner ? (
                <>
                  <button className="btn-primary"><MessageSquare className="w-4 h-4 mr-2" /> Message</button>
                  <button className="btn-secondary"><UserPlus className="w-4 h-4 mr-2" /> Connect</button>
                  <button className="btn-ghost"><Award className="w-4 h-4 mr-2" /> Endorse</button>
                  <button className="btn-ghost"><Share2 className="w-4 h-4" /></button>
                </>
              ) : (
                <button className="btn-primary">Edit Profile</button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
