-- Pravya Platform: Extended Profile Migration
-- Adds all CV/portfolio/introduction tables

-- ─── ENUMS ───────────────────────────────────────
CREATE TYPE publication_type AS ENUM ('blog_post', 'article', 'conference_talk', 'workshop', 'podcast', 'video_tutorial', 'book', 'book_chapter', 'research_paper', 'newsletter', 'open_source_docs');
CREATE TYPE award_category AS ENUM ('hackathon', 'competition', 'community', 'company', 'academic', 'open_source', 'industry', 'personal');
CREATE TYPE coding_platform AS ENUM ('leetcode', 'hackerrank', 'codeforces', 'codechef', 'topcoder', 'kaggle', 'exercism', 'advent_of_code');
CREATE TYPE tool_category AS ENUM ('editor', 'terminal', 'browser', 'design', 'productivity', 'communication', 'devops', 'testing', 'database_tool', 'monitoring', 'ai', 'other');
CREATE TYPE language_proficiency AS ENUM ('native', 'fluent', 'advanced', 'intermediate', 'basic');

-- ─── PUBLICATIONS ────────────────────────────────
CREATE TABLE publications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    publication_type publication_type NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    url VARCHAR(1000),
    publication_name VARCHAR(255),
    cover_image_url VARCHAR(500),
    slides_url VARCHAR(500),
    video_url VARCHAR(500),
    published_date DATE,
    co_authors JSONB,
    tags JSONB,
    view_count INTEGER DEFAULT 0,
    like_count INTEGER DEFAULT 0,
    is_featured BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_publications_user ON publications(user_id);
CREATE INDEX idx_publications_type ON publications(publication_type);

-- ─── AWARDS ──────────────────────────────────────
CREATE TABLE awards (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    issuer VARCHAR(255),
    category award_category NOT NULL,
    description TEXT,
    url VARCHAR(500),
    image_url VARCHAR(500),
    date_received DATE,
    is_featured BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_awards_user ON awards(user_id);

-- ─── RECOMMENDATIONS ─────────────────────────────
CREATE TABLE recommendations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    recommender_id UUID REFERENCES users(id),
    recommender_name VARCHAR(255) NOT NULL,
    recommender_title VARCHAR(255),
    recommender_company VARCHAR(255),
    recommender_photo_url VARCHAR(500),
    recommender_linkedin_url VARCHAR(500),
    relationship_context VARCHAR(255),
    content TEXT NOT NULL,
    skills_highlighted JSONB,
    is_verified BOOLEAN DEFAULT FALSE,
    is_featured BOOLEAN DEFAULT FALSE,
    is_visible BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_recommendations_user ON recommendations(user_id);

-- ─── GITHUB STATS ────────────────────────────────
CREATE TABLE github_stats (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    github_username VARCHAR(100),
    public_repos INTEGER DEFAULT 0,
    total_stars INTEGER DEFAULT 0,
    total_forks INTEGER DEFAULT 0,
    followers INTEGER DEFAULT 0,
    following INTEGER DEFAULT 0,
    total_contributions_last_year INTEGER DEFAULT 0,
    total_prs_merged INTEGER DEFAULT 0,
    total_issues_opened INTEGER DEFAULT 0,
    total_code_reviews INTEGER DEFAULT 0,
    longest_streak_days INTEGER DEFAULT 0,
    current_streak_days INTEGER DEFAULT 0,
    top_languages JSONB,
    pinned_repos JSONB,
    contribution_calendar JSONB,
    organizations JSONB,
    last_synced_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ─── CODING PLATFORM PROFILES ───────────────────
CREATE TABLE coding_platform_profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    platform coding_platform NOT NULL,
    username VARCHAR(255),
    profile_url VARCHAR(500),
    rating INTEGER,
    max_rating INTEGER,
    rank VARCHAR(100),
    problems_solved INTEGER DEFAULT 0,
    contests_participated INTEGER DEFAULT 0,
    global_ranking INTEGER,
    badges JSONB,
    stats_json JSONB,
    last_synced_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_coding_platforms_user ON coding_platform_profiles(user_id);

-- ─── DEVELOPER TOOLS ─────────────────────────────
CREATE TABLE developer_tools (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    category tool_category NOT NULL,
    icon_url VARCHAR(500),
    url VARCHAR(500),
    description VARCHAR(500),
    years_used INTEGER,
    is_primary BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_tools_user ON developer_tools(user_id);

-- ─── SPOKEN LANGUAGES ────────────────────────────
CREATE TABLE spoken_languages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    language VARCHAR(100) NOT NULL,
    proficiency language_proficiency NOT NULL,
    sort_order INTEGER DEFAULT 0
);
CREATE INDEX idx_spoken_langs_user ON spoken_languages(user_id);

-- ─── VOLUNTEER WORK ─────────────────────────────
CREATE TABLE volunteer_work (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    organization VARCHAR(255) NOT NULL,
    role VARCHAR(255) NOT NULL,
    description TEXT,
    url VARCHAR(500),
    start_date DATE,
    end_date DATE,
    is_current BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_volunteer_user ON volunteer_work(user_id);

-- ─── VIDEO INTRODUCTIONS ────────────────────────
CREATE TABLE video_introductions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    video_url VARCHAR(500) NOT NULL,
    thumbnail_url VARCHAR(500),
    duration_seconds INTEGER,
    transcript TEXT,
    is_visible BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ─── SERVICE OFFERINGS ──────────────────────────
CREATE TABLE service_offerings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    service_name VARCHAR(255) NOT NULL,
    description TEXT,
    rate_amount NUMERIC(10,2),
    rate_currency VARCHAR(3) DEFAULT 'USD',
    rate_type VARCHAR(20) DEFAULT 'hourly',
    min_engagement_hours INTEGER,
    is_available BOOLEAN DEFAULT TRUE,
    avg_rating NUMERIC(2,1),
    total_sessions INTEGER DEFAULT 0,
    response_time_hours INTEGER,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_services_user ON service_offerings(user_id);

-- ─── CASE STUDIES ───────────────────────────────
CREATE TABLE case_studies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    slug VARCHAR(255) NOT NULL,
    subtitle VARCHAR(500),
    client_name VARCHAR(255),
    client_logo_url VARCHAR(500),
    cover_image_url VARCHAR(500),
    challenge TEXT,
    approach TEXT,
    solution TEXT,
    results TEXT,
    testimonial_quote TEXT,
    testimonial_author VARCHAR(255),
    technologies_used JSONB,
    metrics JSONB,
    architecture_diagram_url VARCHAR(500),
    screenshots JSONB,
    timeline_weeks INTEGER,
    team_size INTEGER,
    role_description TEXT,
    live_url VARCHAR(500),
    github_url VARCHAR(500),
    is_featured BOOLEAN DEFAULT FALSE,
    is_published BOOLEAN DEFAULT TRUE,
    published_date DATE,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_case_studies_user ON case_studies(user_id);
CREATE INDEX idx_case_studies_slug ON case_studies(user_id, slug);

-- ─── OPEN SOURCE CONTRIBUTIONS ──────────────────
CREATE TABLE open_source_contributions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    repo_name VARCHAR(255) NOT NULL,
    repo_owner VARCHAR(255) NOT NULL,
    repo_url VARCHAR(500) NOT NULL,
    contribution_type VARCHAR(50),
    description TEXT,
    prs_merged INTEGER DEFAULT 0,
    issues_resolved INTEGER DEFAULT 0,
    repo_stars INTEGER DEFAULT 0,
    role VARCHAR(100),
    is_featured BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_oss_user ON open_source_contributions(user_id);

-- ─── AVAILABILITY SCHEDULE ──────────────────────
CREATE TABLE availability_schedules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    timezone VARCHAR(100) DEFAULT 'UTC',
    available_hours_json JSONB,
    next_available_date DATE,
    booking_url VARCHAR(500),
    max_hours_per_week INTEGER,
    is_accepting_clients BOOLEAN DEFAULT TRUE,
    preferred_contact_method VARCHAR(50),
    intro_message TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ─── CONTACT INQUIRIES ──────────────────────────
CREATE TABLE contact_inquiries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    sender_name VARCHAR(255) NOT NULL,
    sender_email VARCHAR(255) NOT NULL,
    sender_company VARCHAR(255),
    inquiry_type VARCHAR(50) NOT NULL,
    subject VARCHAR(500) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    is_archived BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_contact_user ON contact_inquiries(user_id);
CREATE INDEX idx_contact_unread ON contact_inquiries(user_id, is_read) WHERE is_read = FALSE;

-- ─── TRIGGERS ────────────────────────────────────
CREATE TRIGGER trg_github_updated_at BEFORE UPDATE ON github_stats FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER trg_case_studies_updated_at BEFORE UPDATE ON case_studies FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER trg_availability_updated_at BEFORE UPDATE ON availability_schedules FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
