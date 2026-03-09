import type { Metadata } from 'next';
import PublicProfileClient from './client';

interface Props {
  params: { username: string };
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  try {
    const res = await fetch(`${API_URL}/api/v1/profile/${params.username}`, { next: { revalidate: 60 } });
    if (!res.ok) return { title: 'Profile Not Found' };
    const json = await res.json();
    const user = json.data;
    const title = `${user.full_name}${user.professional_title ? ` — ${user.professional_title}` : ''} | Pravya`;
    const description = user.bio?.slice(0, 160) || `${user.full_name}'s verified professional profile on Pravya.`;

    return {
      title,
      description,
      openGraph: {
        title,
        description,
        type: 'profile',
        url: `https://pravya.com/u/${params.username}`,
        images: user.profile_photo_url ? [{ url: user.profile_photo_url }] : [],
      },
      twitter: { card: 'summary', title, description },
      alternates: { canonical: `https://pravya.com/u/${params.username}` },
      other: {
        'profile:first_name': user.full_name.split(' ')[0] || '',
        'profile:last_name': user.full_name.split(' ').slice(1).join(' ') || '',
        'profile:username': params.username,
      },
    };
  } catch {
    return { title: 'Profile | Pravya' };
  }
}

export default async function PublicProfilePage({ params }: Props) {
  let profileData = null;
  try {
    const res = await fetch(`${API_URL}/api/v1/profile/${params.username}`, { next: { revalidate: 60 } });
    if (res.ok) {
      const json = await res.json();
      profileData = json.data;
    }
  } catch {
    // Will show error state
  }

  // JSON-LD structured data
  const jsonLd = profileData ? {
    '@context': 'https://schema.org',
    '@type': 'ProfilePage',
    mainEntity: {
      '@type': 'Person',
      name: profileData.full_name,
      jobTitle: profileData.professional_title,
      worksFor: profileData.current_company ? { '@type': 'Organization', name: profileData.current_company } : undefined,
      url: `https://pravya.com/u/${params.username}`,
      image: profileData.profile_photo_url,
      sameAs: [profileData.linkedin_url, profileData.github_url, profileData.twitter_url].filter(Boolean),
    },
  } : null;

  return (
    <>
      {jsonLd && (
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      )}
      <PublicProfileClient initialData={profileData} username={params.username} />
    </>
  );
}
