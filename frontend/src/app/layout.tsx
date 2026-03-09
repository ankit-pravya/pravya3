import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import '@/styles/globals.css';
import Providers from './providers';

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
});

export const metadata: Metadata = {
  title: {
    default: 'Pravya — Verified Professional Network for Tech',
    template: '%s | Pravya',
  },
  description: 'Professional networking platform for tech professionals. Verified skills, career intelligence, and monetization.',
  metadataBase: new URL('https://pravya.com'),
  openGraph: {
    type: 'website',
    locale: 'en_US',
    siteName: 'Pravya',
  },
  twitter: {
    card: 'summary_large_image',
  },
  robots: {
    index: true,
    follow: true,
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning className={inter.variable}>
      <body className="min-h-screen bg-background font-sans antialiased">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
