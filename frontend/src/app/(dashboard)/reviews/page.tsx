'use client';

import { Code2, Clock, CheckCircle, Star } from 'lucide-react';
import { Button, EmptyState } from '@/components/ui';

export default function ReviewsPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-[var(--text)]">Peer Reviews</h1>
          <p className="text-sm text-[var(--text-light)] mt-1">Review code submissions and earn recognition</p>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="card-static p-5">
          <div className="flex items-center gap-2 mb-2"><Clock className="w-5 h-5 text-warning" /></div>
          <p className="text-2xl font-bold text-[var(--text)]">3</p>
          <p className="text-xs text-[var(--text-light)]">Pending Reviews</p>
        </div>
        <div className="card-static p-5">
          <div className="flex items-center gap-2 mb-2"><CheckCircle className="w-5 h-5 text-success" /></div>
          <p className="text-2xl font-bold text-[var(--text)]">47</p>
          <p className="text-xs text-[var(--text-light)]">Reviews Completed</p>
        </div>
        <div className="card-static p-5">
          <div className="flex items-center gap-2 mb-2"><Star className="w-5 h-5 text-pravya-primary" /></div>
          <p className="text-2xl font-bold text-[var(--text)]">4.8</p>
          <p className="text-xs text-[var(--text-light)]">Avg Review Quality Score</p>
        </div>
      </div>

      {/* Queue */}
      <div className="card-static p-6">
        <h2 className="text-lg font-semibold text-[var(--text)] mb-4">Review Queue</h2>
        <EmptyState
          icon={<Code2 className="w-12 h-12" />}
          title="No reviews in queue"
          description="When assessments need peer review, they'll appear here."
        />
      </div>
    </div>
  );
}
