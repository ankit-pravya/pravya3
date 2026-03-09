import Link from 'next/link';

export default function NotFound() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-background p-4">
      <div className="text-center max-w-md">
        <div className="w-16 h-16 bg-pravya-gradient rounded-2xl flex items-center justify-center text-white font-bold text-2xl mx-auto mb-6">P</div>
        <h1 className="text-6xl font-bold text-[var(--text)] mb-2">404</h1>
        <p className="text-lg text-[var(--text-secondary)] mb-6">The page you&apos;re looking for doesn&apos;t exist or has been moved.</p>
        <div className="flex gap-3 justify-center">
          <Link href="/dashboard" className="btn-primary">Go to Dashboard</Link>
          <Link href="/" className="btn-secondary">Home</Link>
        </div>
      </div>
    </div>
  );
}
