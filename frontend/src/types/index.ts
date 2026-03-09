/* ─── API Response Types ─────────────────────── */
export interface APIResponse<T = unknown> {
  success: boolean;
  data: T;
  meta?: PaginationMeta;
  errors?: APIError[];
}

export interface PaginationMeta {
  page: number;
  per_page: number;
  total: number;
  total_pages: number;
}

export interface APIError {
  field?: string;
  message: string;
  code: string;
}

/* ─── User & Profile ─────────────────────────── */
export interface User {
  id: string;
  email: string;
  full_name: string;
  username: string;
  professional_title?: string;
  current_company?: string;
  location?: string;
  remote_preference?: 'remote' | 'hybrid' | 'onsite';
  bio?: string;
  pronouns?: string;
  profile_photo_url?: string;
  banner_image_url?: string;
  phone?: string;
  website_url?: string;
  linkedin_url?: string;
  github_url?: string;
  twitter_url?: string;
  is_verified: boolean;
  is_open_to_work: boolean;
  is_hiring: boolean;
  is_open_to_collab: boolean;
  profile_completeness: number;
  created_at: string;
}

export interface ProfileUpdate {
  full_name?: string;
  professional_title?: string;
  current_company?: string;
  location?: string;
  remote_preference?: string;
  bio?: string;
  pronouns?: string;
  phone?: string;
  website_url?: string;
  linkedin_url?: string;
  github_url?: string;
  twitter_url?: string;
  is_open_to_work?: boolean;
  is_hiring?: boolean;
  is_open_to_collab?: boolean;
}

export interface PublicProfile extends User {
  skills: UserSkill[];
  work_experiences: WorkExperience[];
  education: EducationEntry[];
  certifications: Certification[];
  portfolio: PortfolioProject[];
}

/* ─── Skills ─────────────────────────────────── */
export interface Skill {
  id: string;
  name: string;
  slug: string;
  category: SkillCategory;
  icon_url?: string;
  description?: string;
}

export type SkillCategory =
  | 'language' | 'framework' | 'database' | 'cloud'
  | 'devops' | 'testing' | 'system_design' | 'soft_skill' | 'other';

export type SkillLevel = 'learning_path' | 'developing' | 'competent' | 'advanced' | 'expert';
export type SkillTrend = 'improving' | 'stable' | 'declining';

export interface UserSkill {
  id: string;
  skill_id: string;
  skill_name?: string;
  skill_category?: string;
  score: number;
  level: SkillLevel;
  percentile_rank?: number;
  trend: SkillTrend;
  last_assessed_at?: string;
  next_reassessment_due?: string;
  verification_hash?: string;
  peer_endorsement_count: number;
  is_verified: boolean;
  visibility: string;
  score_components?: ScoreComponent[];
}

export interface ScoreComponent {
  component_name: string;
  weight: number;
  score: number;
}

/* ─── Work Experience ────────────────────────── */
export interface WorkExperience {
  id: string;
  company_name: string;
  company_logo_url?: string;
  job_title: string;
  employment_type?: string;
  location?: string;
  is_remote: boolean;
  start_date: string;
  end_date?: string;
  is_current: boolean;
  description?: string;
  responsibilities?: string[];
  achievements?: { description: string; metric?: string; value?: string }[];
  technologies_used?: string[];
  team_size?: number;
  is_verified: boolean;
}

/* ─── Education ──────────────────────────────── */
export interface EducationEntry {
  id: string;
  institution_name: string;
  institution_logo_url?: string;
  degree?: string;
  field_of_study?: string;
  gpa?: number;
  show_gpa: boolean;
  start_date?: string;
  end_date?: string;
  is_current: boolean;
  description?: string;
}

/* ─── Certifications ─────────────────────────── */
export interface Certification {
  id: string;
  name: string;
  issuing_organization?: string;
  issue_date?: string;
  expiry_date?: string;
  credential_id?: string;
  credential_url?: string;
  is_verified: boolean;
}

/* ─── Portfolio ──────────────────────────────── */
export interface PortfolioProject {
  id: string;
  title: string;
  description?: string;
  project_type?: 'personal' | 'open_source' | 'professional' | 'hackathon';
  technologies?: string[];
  live_url?: string;
  github_url?: string;
  architecture_diagram_url?: string;
  screenshots?: { url: string; caption?: string }[];
  impact_metrics?: { label: string; value: string }[];
  start_date?: string;
  end_date?: string;
  is_featured: boolean;
}

/* ─── Assessments ────────────────────────────── */
export interface AssessmentAttempt {
  id: string;
  skill_id: string;
  skill_name?: string;
  assessment_type: string;
  score: number;
  max_score: number;
  percentage: number;
  duration_seconds?: number;
  passed: boolean;
  badge_earned?: string;
  percentile?: number;
  started_at?: string;
  completed_at?: string;
}

/* ─── Endorsements ───────────────────────────── */
export interface Endorsement {
  id: string;
  endorser_id: string;
  endorser_name?: string;
  skill_id: string;
  skill_name?: string;
  message?: string;
  created_at: string;
}

/* ─── Activity ───────────────────────────────── */
export interface Activity {
  id: string;
  activity_type: string;
  title: string;
  description?: string;
  metadata?: Record<string, unknown>;
  created_at: string;
}

export interface ContributionDay {
  date: string;
  count: number;
}

/* ─── Privacy Settings ───────────────────────── */
export interface PrivacySettings {
  show_skill_scores: boolean;
  share_learning_progress: boolean;
  anonymous_peer_reviews: boolean;
  profile_visibility: string;
  email_visibility: string;
  phone_visibility: string;
  assessment_visibility: string;
  earnings_visibility: string;
  notification_email_frequency: string;
  enable_retake_reminders: boolean;
  reminder_timing: string;
  daily_practice_challenges: boolean;
  skill_gap_analysis_reports: boolean;
  learning_path_updates: boolean;
  practice_difficulty: string;
}

/* ─── Auth ───────────────────────────────────── */
export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name: string;
  username: string;
}
