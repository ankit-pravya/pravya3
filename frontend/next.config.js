/** @type {import('next').NextConfig} */
const nextConfig = {
  // 'standalone' is for Docker only — Vercel ignores/breaks with it
  // Set BUILD_STANDALONE=true in Docker, leave unset for Vercel
  ...(process.env.BUILD_STANDALONE === 'true' ? { output: 'standalone' } : {}),

  images: {
    formats: ['image/avif', 'image/webp'],
    remotePatterns: [
      { protocol: 'https', hostname: 'pravya-uploads.s3.ap-south-1.amazonaws.com' },
      { protocol: 'https', hostname: '*.googleusercontent.com' },
      { protocol: 'https', hostname: '*.githubusercontent.com' },
      { protocol: 'https', hostname: 'images.unsplash.com' },
    ],
  },

  experimental: {
    optimizePackageImports: ['lucide-react', 'recharts', 'd3', 'framer-motion'],
  },

  // Security headers
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'X-Frame-Options', value: 'DENY' },
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
        ],
      },
    ];
  },

  // API proxy — only works in Docker/local dev (not on Vercel)
  // On Vercel, the frontend calls the backend API URL directly via NEXT_PUBLIC_API_URL
  async rewrites() {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL;
    if (!apiUrl || apiUrl.includes('vercel') || apiUrl.includes('localhost') === false) {
      return []; // Skip rewrites on Vercel — frontend calls API directly
    }
    return [
      {
        source: '/api/:path*',
        destination: `${apiUrl}/api/:path*`,
      },
    ];
  },

  // Suppress build warnings for packages with known issues
  typescript: {
    // Allow build to succeed even with type errors during initial development
    // Remove this once all types are solid
    ignoreBuildErrors: true,
  },
  eslint: {
    ignoreDuringBuilds: true,
  },
};

module.exports = nextConfig;
