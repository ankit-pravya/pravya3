/* Extended profile types for the comprehensive CV/portfolio sections */

export interface PublicationData {
  id: string;
  publication_type: 'blog_post' | 'article' | 'conference_talk' | 'workshop' | 'podcast' | 'video_tutorial' | 'book' | 'research_paper';
  title: string;
  description?: string;
  url?: string;
  publication_name?: string;
  cover_image_url?: string;
  slides_url?: string;
  video_url?: string;
  published_date?: string;
  co_authors?: Array<{name: string; url?: string}>;
  tags?: string[];
  view_count: number;
  like_count: number;
  is_featured: boolean;
}

export interface AwardData {
  id: string;
  title: string;
  issuer?: string;
  category: string;
  description?: string;
  url?: string;
  image_url?: string;
  date_received?: string;
  is_featured: boolean;
}

export interface RecommendationData {
  id: string;
  recommender_name: string;
  recommender_title?: string;
  recommender_company?: string;
  recommender_photo_url?: string;
  recommender_linkedin_url?: string;
  relationship_context?: string;
  content: string;
  skills_highlighted?: string[];
  is_verified: boolean;
  is_featured: boolean;
  created_at: string;
}

export interface GitHubData {
  github_username: string;
  public_repos: number;
  total_stars: number;
  total_forks: number;
  followers: number;
  following: number;
  total_contributions_last_year: number;
  total_prs_merged: number;
  total_issues_opened: number;
  total_code_reviews: number;
  longest_streak_days: number;
  current_streak_days: number;
  top_languages: Record<string, number> | null;
  pinned_repos: Array<{name: string; description: string; stars: number; forks: number; language: string; url: string}> | null;
  contribution_calendar: Record<string, number> | null;
  organizations: Array<{name: string; avatar_url: string}> | null;
  last_synced_at?: string;
}

export interface CodingPlatformData {
  id: string;
  platform: string;
  username: string;
  profile_url?: string;
  rating?: number;
  max_rating?: number;
  rank?: string;
  problems_solved: number;
  contests_participated: number;
  global_ranking?: number;
  badges?: Array<{name: string; icon?: string}>;
  stats?: Record<string, unknown>;
}

export interface DeveloperToolData {
  id: string;
  name: string;
  category: string;
  icon_url?: string;
  url?: string;
  description?: string;
  years_used?: number;
  is_primary: boolean;
}

export interface SpokenLanguageData {
  language: string;
  proficiency: 'native' | 'fluent' | 'advanced' | 'intermediate' | 'basic';
}

export interface VolunteerData {
  id: string;
  organization: string;
  role: string;
  description?: string;
  url?: string;
  start_date?: string;
  end_date?: string;
  is_current: boolean;
}

export interface ServiceOfferingData {
  id: string;
  service_name: string;
  description?: string;
  rate_amount?: number;
  rate_currency: string;
  rate_type: string;
  min_engagement_hours?: number;
  is_available: boolean;
  avg_rating?: number;
  total_sessions: number;
  response_time_hours?: number;
}

export interface CaseStudyData {
  id: string;
  title: string;
  slug: string;
  subtitle?: string;
  client_name?: string;
  client_logo_url?: string;
  cover_image_url?: string;
  challenge?: string;
  approach?: string;
  solution?: string;
  results?: string;
  testimonial_quote?: string;
  testimonial_author?: string;
  technologies_used?: string[];
  metrics?: Array<{label: string; value: string; improvement?: string}>;
  architecture_diagram_url?: string;
  screenshots?: Array<{url: string; caption?: string}>;
  timeline_weeks?: number;
  team_size?: number;
  role_description?: string;
  live_url?: string;
  github_url?: string;
  is_featured: boolean;
  published_date?: string;
}

export interface OSSContributionData {
  id: string;
  repo_name: string;
  repo_owner: string;
  repo_url: string;
  contribution_type: string;
  description?: string;
  prs_merged: number;
  issues_resolved: number;
  repo_stars: number;
  role?: string;
  is_featured: boolean;
}

export interface AvailabilityData {
  timezone?: string;
  available_hours_json?: Record<string, Array<{start: string; end: string}>>;
  next_available_date?: string;
  booking_url?: string;
  max_hours_per_week?: number;
  is_accepting_clients: boolean;
  preferred_contact_method?: string;
  intro_message?: string;
}

export interface VideoIntroData {
  video_url: string;
  thumbnail_url?: string;
  duration_seconds?: number;
}

export interface ContactInquiryData {
  id: string;
  sender_name: string;
  sender_email: string;
  sender_company?: string;
  inquiry_type: string;
  subject: string;
  message: string;
  is_read: boolean;
  created_at: string;
}

/** The complete extended profile bundle returned by the public API */
export interface ExtendedProfileData {
  publications: PublicationData[];
  awards: AwardData[];
  recommendations: RecommendationData[];
  github: GitHubData | null;
  coding_platforms: CodingPlatformData[];
  tools: DeveloperToolData[];
  languages: SpokenLanguageData[];
  volunteer: VolunteerData[];
  services: ServiceOfferingData[];
  case_studies: CaseStudyData[];
  oss_contributions: OSSContributionData[];
  availability: AvailabilityData | null;
  video_introduction: VideoIntroData | null;
}
