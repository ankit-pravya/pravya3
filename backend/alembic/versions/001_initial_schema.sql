-- Pravya Platform: Initial Migration
-- Generates all tables, indexes, triggers, and seed data

-- Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- ─── ENUM TYPES ──────────────────────────────────
CREATE TYPE remote_preference AS ENUM ('remote', 'hybrid', 'onsite');
CREATE TYPE account_status AS ENUM ('active', 'suspended', 'deactivated');
CREATE TYPE skill_category AS ENUM ('language', 'framework', 'database', 'cloud', 'devops', 'testing', 'system_design', 'soft_skill', 'other');
CREATE TYPE skill_level AS ENUM ('learning_path', 'developing', 'competent', 'advanced', 'expert');
CREATE TYPE skill_trend AS ENUM ('improving', 'stable', 'declining');
CREATE TYPE visibility AS ENUM ('public', 'recruiters_only', 'connections', 'private');
CREATE TYPE employment_type AS ENUM ('full_time', 'part_time', 'contract', 'freelance', 'internship');
CREATE TYPE project_type AS ENUM ('personal', 'open_source', 'professional', 'hackathon');
CREATE TYPE assessment_type AS ENUM ('mcq', 'live_coding', 'system_design', 'code_review', 'debugging');
CREATE TYPE review_status AS ENUM ('pending', 'in_progress', 'submitted', 'validated');
CREATE TYPE activity_type AS ENUM ('assessment_taken', 'review_given', 'project_added', 'skill_updated', 'badge_earned', 'endorsement_received', 'profile_updated', 'certification_added');
CREATE TYPE profile_visibility AS ENUM ('public', 'recruiters_only', 'private');
CREATE TYPE contact_visibility AS ENUM ('public', 'connections', 'private');
CREATE TYPE email_frequency AS ENUM ('instant', 'daily', 'weekly', 'never');
CREATE TYPE reminder_timing AS ENUM ('1_month', '2_weeks', '1_week');
CREATE TYPE practice_difficulty AS ENUM ('adaptive', 'easy', 'medium', 'hard');
CREATE TYPE service_type AS ENUM ('mock_interview', 'code_review', 'consulting', 'freelance');
CREATE TYPE earning_status AS ENUM ('pending', 'completed', 'paid_out');
CREATE TYPE connection_status AS ENUM ('pending', 'accepted', 'declined', 'blocked');
CREATE TYPE oauth_provider AS ENUM ('github', 'google', 'linkedin', 'gitlab', 'bitbucket', 'stackoverflow', 'kaggle');

-- ─── USERS ───────────────────────────────────────
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255),
    full_name VARCHAR(255) NOT NULL,
    username VARCHAR(100) NOT NULL UNIQUE,
    professional_title VARCHAR(255),
    current_company VARCHAR(255),
    location VARCHAR(255),
    remote_preference remote_preference,
    bio TEXT,
    pronouns VARCHAR(50),
    profile_photo_url VARCHAR(500),
    banner_image_url VARCHAR(500),
    phone VARCHAR(50),
    website_url VARCHAR(500),
    linkedin_url VARCHAR(500),
    github_url VARCHAR(500),
    twitter_url VARCHAR(500),
    is_verified BOOLEAN DEFAULT FALSE,
    is_open_to_work BOOLEAN DEFAULT FALSE,
    is_hiring BOOLEAN DEFAULT FALSE,
    is_open_to_collab BOOLEAN DEFAULT FALSE,
    profile_completeness INTEGER DEFAULT 0,
    email_verified BOOLEAN DEFAULT FALSE,
    last_login_at TIMESTAMPTZ,
    account_status account_status DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_location ON users USING gin(location gin_trgm_ops);
CREATE INDEX idx_users_full_name ON users USING gin(full_name gin_trgm_ops);
CREATE INDEX idx_users_professional_title ON users USING gin(professional_title gin_trgm_ops);
CREATE INDEX idx_users_status ON users(account_status) WHERE account_status = 'active';
CREATE INDEX idx_users_open_to_work ON users(is_open_to_work) WHERE is_open_to_work = TRUE;

-- ─── SKILLS ──────────────────────────────────────
CREATE TABLE skills (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    slug VARCHAR(255) NOT NULL UNIQUE,
    category skill_category NOT NULL,
    icon_url VARCHAR(500),
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_skills_category ON skills(category);
CREATE INDEX idx_skills_slug ON skills(slug);
CREATE INDEX idx_skills_name_trgm ON skills USING gin(name gin_trgm_ops);

-- ─── USER SKILLS ─────────────────────────────────
CREATE TABLE user_skills (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skill_id UUID NOT NULL REFERENCES skills(id),
    score NUMERIC(3,1) DEFAULT 0 CHECK (score >= 0 AND score <= 10),
    level skill_level DEFAULT 'learning_path',
    percentile_rank INTEGER CHECK (percentile_rank >= 0 AND percentile_rank <= 100),
    trend skill_trend DEFAULT 'stable',
    last_assessed_at TIMESTAMPTZ,
    next_reassessment_due TIMESTAMPTZ,
    verification_hash VARCHAR(255),
    peer_endorsement_count INTEGER DEFAULT 0,
    is_verified BOOLEAN DEFAULT FALSE,
    visibility visibility DEFAULT 'public',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT uq_user_skill UNIQUE(user_id, skill_id)
);

CREATE INDEX idx_user_skills_user ON user_skills(user_id);
CREATE INDEX idx_user_skills_skill ON user_skills(skill_id);
CREATE INDEX idx_user_skills_score ON user_skills(score DESC);
CREATE INDEX idx_user_skills_verified ON user_skills(is_verified) WHERE is_verified = TRUE;

-- ─── SKILL SCORE COMPONENTS ─────────────────────
CREATE TABLE skill_score_components (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_skill_id UUID NOT NULL REFERENCES user_skills(id) ON DELETE CASCADE,
    component_name VARCHAR(100) NOT NULL,
    weight NUMERIC(3,2) NOT NULL CHECK (weight >= 0 AND weight <= 1),
    score NUMERIC(3,1) NOT NULL CHECK (score >= 0 AND score <= 10),
    assessed_at TIMESTAMPTZ
);

CREATE INDEX idx_score_components_user_skill ON skill_score_components(user_skill_id);

-- ─── WORK EXPERIENCES ────────────────────────────
CREATE TABLE work_experiences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    company_name VARCHAR(255) NOT NULL,
    company_logo_url VARCHAR(500),
    job_title VARCHAR(255) NOT NULL,
    employment_type employment_type,
    location VARCHAR(255),
    is_remote BOOLEAN DEFAULT FALSE,
    start_date DATE NOT NULL,
    end_date DATE,
    is_current BOOLEAN DEFAULT FALSE,
    description TEXT,
    responsibilities JSONB,
    achievements JSONB,
    technologies_used UUID[],
    team_size INTEGER,
    is_verified BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT chk_dates CHECK (end_date IS NULL OR end_date >= start_date)
);

CREATE INDEX idx_work_exp_user ON work_experiences(user_id);
CREATE INDEX idx_work_exp_dates ON work_experiences(start_date DESC, end_date DESC);

-- ─── EDUCATION ───────────────────────────────────
CREATE TABLE education (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    institution_name VARCHAR(255) NOT NULL,
    institution_logo_url VARCHAR(500),
    degree VARCHAR(255),
    field_of_study VARCHAR(255),
    gpa NUMERIC(3,2) CHECK (gpa >= 0 AND gpa <= 10),
    show_gpa BOOLEAN DEFAULT FALSE,
    start_date DATE,
    end_date DATE,
    is_current BOOLEAN DEFAULT FALSE,
    description TEXT,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_education_user ON education(user_id);

-- ─── CERTIFICATIONS ─────────────────────────────
CREATE TABLE certifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    issuing_organization VARCHAR(255),
    issue_date DATE,
    expiry_date DATE,
    credential_id VARCHAR(255),
    credential_url VARCHAR(500),
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_certs_user ON certifications(user_id);

-- ─── PORTFOLIO PROJECTS ─────────────────────────
CREATE TABLE portfolio_projects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    project_type project_type,
    technologies UUID[],
    live_url VARCHAR(500),
    github_url VARCHAR(500),
    architecture_diagram_url VARCHAR(500),
    screenshots JSONB,
    impact_metrics JSONB,
    start_date DATE,
    end_date DATE,
    is_featured BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_portfolio_user ON portfolio_projects(user_id);
CREATE INDEX idx_portfolio_featured ON portfolio_projects(user_id, is_featured) WHERE is_featured = TRUE;

-- ─── ASSESSMENT ATTEMPTS ────────────────────────
CREATE TABLE assessment_attempts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skill_id UUID NOT NULL REFERENCES skills(id),
    assessment_type assessment_type NOT NULL,
    score NUMERIC(5,2) DEFAULT 0,
    max_score NUMERIC(5,2) DEFAULT 100,
    percentage NUMERIC(5,2) DEFAULT 0,
    duration_seconds INTEGER,
    passed BOOLEAN DEFAULT FALSE,
    badge_earned VARCHAR(100),
    percentile INTEGER,
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_assessments_user ON assessment_attempts(user_id);
CREATE INDEX idx_assessments_skill ON assessment_attempts(skill_id);
CREATE INDEX idx_assessments_date ON assessment_attempts(created_at DESC);

-- ─── ENDORSEMENTS ───────────────────────────────
CREATE TABLE endorsements (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    endorser_id UUID NOT NULL REFERENCES users(id),
    endorsed_user_id UUID NOT NULL REFERENCES users(id),
    skill_id UUID NOT NULL REFERENCES skills(id),
    message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT uq_endorsement UNIQUE(endorser_id, endorsed_user_id, skill_id),
    CONSTRAINT chk_no_self_endorse CHECK (endorser_id != endorsed_user_id)
);

CREATE INDEX idx_endorsements_endorsed ON endorsements(endorsed_user_id);
CREATE INDEX idx_endorsements_skill ON endorsements(skill_id);

-- ─── PEER REVIEWS ───────────────────────────────
CREATE TABLE peer_reviews (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    reviewer_id UUID NOT NULL REFERENCES users(id),
    assessment_attempt_id UUID NOT NULL REFERENCES assessment_attempts(id),
    code_quality_score NUMERIC(3,1) CHECK (code_quality_score >= 0 AND code_quality_score <= 10),
    performance_score NUMERIC(3,1) CHECK (performance_score >= 0 AND performance_score <= 10),
    understanding_score NUMERIC(3,1) CHECK (understanding_score >= 0 AND understanding_score <= 10),
    edge_cases_score NUMERIC(3,1) CHECK (edge_cases_score >= 0 AND edge_cases_score <= 10),
    overall_score NUMERIC(3,1),
    feedback TEXT,
    is_anonymous BOOLEAN DEFAULT TRUE,
    status review_status DEFAULT 'pending',
    submitted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_reviews_reviewer ON peer_reviews(reviewer_id);
CREATE INDEX idx_reviews_assessment ON peer_reviews(assessment_attempt_id);
CREATE INDEX idx_reviews_status ON peer_reviews(status) WHERE status = 'pending';

-- ─── ACTIVITY LOG ───────────────────────────────
CREATE TABLE activity_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    activity_type activity_type NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    metadata_json JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_activity_user ON activity_log(user_id);
CREATE INDEX idx_activity_date ON activity_log(created_at DESC);
CREATE INDEX idx_activity_type ON activity_log(activity_type);

-- ─── PROFILE PRIVACY SETTINGS ───────────────────
CREATE TABLE profile_privacy_settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    show_skill_scores BOOLEAN DEFAULT TRUE,
    share_learning_progress BOOLEAN DEFAULT FALSE,
    anonymous_peer_reviews BOOLEAN DEFAULT TRUE,
    profile_visibility profile_visibility DEFAULT 'public',
    email_visibility contact_visibility DEFAULT 'connections',
    phone_visibility contact_visibility DEFAULT 'private',
    assessment_visibility profile_visibility DEFAULT 'public',
    earnings_visibility VARCHAR(20) DEFAULT 'private',
    notification_email_frequency email_frequency DEFAULT 'daily',
    enable_retake_reminders BOOLEAN DEFAULT TRUE,
    reminder_timing reminder_timing DEFAULT '1_month',
    daily_practice_challenges BOOLEAN DEFAULT TRUE,
    skill_gap_analysis_reports BOOLEAN DEFAULT TRUE,
    learning_path_updates BOOLEAN DEFAULT FALSE,
    practice_difficulty practice_difficulty DEFAULT 'adaptive',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ─── USER EARNINGS ──────────────────────────────
CREATE TABLE user_earnings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    service_type service_type NOT NULL,
    amount NUMERIC(10,2) NOT NULL CHECK (amount >= 0),
    currency VARCHAR(3) DEFAULT 'USD',
    status earning_status DEFAULT 'pending',
    client_rating NUMERIC(2,1) CHECK (client_rating >= 0 AND client_rating <= 5),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_earnings_user ON user_earnings(user_id);
CREATE INDEX idx_earnings_status ON user_earnings(status);

-- ─── CONNECTIONS ────────────────────────────────
CREATE TABLE connections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    requester_id UUID NOT NULL REFERENCES users(id),
    receiver_id UUID NOT NULL REFERENCES users(id),
    status connection_status DEFAULT 'pending',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT uq_connection UNIQUE(requester_id, receiver_id),
    CONSTRAINT chk_no_self_connect CHECK (requester_id != receiver_id)
);

CREATE INDEX idx_connections_requester ON connections(requester_id);
CREATE INDEX idx_connections_receiver ON connections(receiver_id);
CREATE INDEX idx_connections_status ON connections(status);

-- ─── OAUTH ACCOUNTS ─────────────────────────────
CREATE TABLE oauth_accounts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider oauth_provider NOT NULL,
    provider_user_id VARCHAR(255) NOT NULL,
    access_token TEXT,
    refresh_token TEXT,
    token_expires_at TIMESTAMPTZ,
    profile_data JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT uq_oauth UNIQUE(provider, provider_user_id)
);

CREATE INDEX idx_oauth_user ON oauth_accounts(user_id);

-- ─── REFRESH TOKENS ─────────────────────────────
CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL,
    device_info VARCHAR(500),
    ip_address INET,
    expires_at TIMESTAMPTZ NOT NULL,
    is_revoked BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_refresh_token_hash ON refresh_tokens(token_hash);
CREATE INDEX idx_refresh_tokens_user ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_active ON refresh_tokens(user_id, is_revoked, expires_at) WHERE is_revoked = FALSE;

-- ─── NOTIFICATIONS ──────────────────────────────
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    title VARCHAR(255) NOT NULL,
    body TEXT,
    action_url VARCHAR(500),
    is_read BOOLEAN DEFAULT FALSE,
    metadata_json JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_notifications_unread ON notifications(user_id, is_read) WHERE is_read = FALSE;

-- ─── SAVED SEARCHES / JOBS ──────────────────────
CREATE TABLE saved_searches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255),
    query JSONB NOT NULL,
    notify_new_results BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ─── AUTOMATED UPDATED_AT TRIGGER ───────────────
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER trg_user_skills_updated_at BEFORE UPDATE ON user_skills FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER trg_work_exp_updated_at BEFORE UPDATE ON work_experiences FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER trg_education_updated_at BEFORE UPDATE ON education FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER trg_portfolio_updated_at BEFORE UPDATE ON portfolio_projects FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER trg_connections_updated_at BEFORE UPDATE ON connections FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER trg_privacy_updated_at BEFORE UPDATE ON profile_privacy_settings FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ─── ROW LEVEL SECURITY ─────────────────────────
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_skills ENABLE ROW LEVEL SECURITY;
ALTER TABLE work_experiences ENABLE ROW LEVEL SECURITY;
ALTER TABLE education ENABLE ROW LEVEL SECURITY;
ALTER TABLE certifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE portfolio_projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE profile_privacy_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_earnings ENABLE ROW LEVEL SECURITY;
ALTER TABLE refresh_tokens ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;

-- Ensure application role can bypass RLS (app handles access control)
-- CREATE ROLE pravya_app LOGIN PASSWORD 'change_me' BYPASSRLS;
-- GRANT ALL ON ALL TABLES IN SCHEMA public TO pravya_app;
