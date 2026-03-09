# Pravya — Verified Professional Network for Tech

> Full-stack professional networking platform with blockchain-verified skills, real-time assessments, peer reviews, career intelligence, and monetization. Built for 50,000+ tech professionals.

## Architecture

```
┌──────────────┐    ┌──────────────┐    ┌──────────────────────────┐
│   CloudFront │────│     ALB      │────│  ECS Fargate Cluster     │
│   (CDN+WAF)  │    │  (HTTPS/TLS) │    │  ┌──────┐ ┌──────────┐  │
└──────────────┘    └──────────────┘    │  │ Next │ │ FastAPI  │  │
                                         │  │ .js  │ │ Backend  │  │
                                         │  └──────┘ └──────────┘  │
                                         │  ┌──────────────────┐   │
                                         │  │ Celery Workers   │   │
                                         │  └──────────────────┘   │
                                         └──────────────────────────┘
                                                    │
                              ┌──────────┬──────────┼──────────┐
                              │          │          │          │
                         ┌────▼───┐ ┌────▼───┐ ┌───▼────┐ ┌──▼──┐
                         │Postgres│ │ Redis  │ │   S3   │ │ ES  │
                         │ 16 RDS│ │ElastiC.│ │Uploads │ │     │
                         └────────┘ └────────┘ └────────┘ └─────┘
```

## Tech Stack

| Layer          | Technology                                                   |
|----------------|--------------------------------------------------------------|
| Frontend       | Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS |
| State          | Zustand (client), TanStack Query (server state)             |
| Backend        | FastAPI (Python 3.12), async SQLAlchemy 2.0                 |
| Database       | PostgreSQL 16, Redis 7, Elasticsearch 8                     |
| Auth           | JWT (access + refresh tokens), bcrypt, OAuth 2.0            |
| File Storage   | AWS S3 with presigned URLs                                  |
| Background     | Celery + Redis                                              |
| Infrastructure | Terraform, Docker, ECS Fargate, ALB, CloudFront, WAF        |
| CI/CD          | GitHub Actions (lint → test → build → deploy)               |

## Project Structure

```
pravya/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── api/v1/            # 50+ API endpoints
│   │   │   ├── auth.py        # Register, login, refresh, OAuth
│   │   │   ├── profile.py     # Profile CRUD, photo upload
│   │   │   ├── skills.py      # Skills catalog, user skills
│   │   │   ├── experience.py  # Work experience CRUD
│   │   │   ├── education.py   # Education & certifications
│   │   │   ├── portfolio.py   # Portfolio projects CRUD
│   │   │   ├── assessments.py # Assessment history, reviews, activity
│   │   │   ├── connections.py # Connection requests, accept/decline
│   │   │   └── search.py      # Full-text search (users, skills)
│   │   ├── models/            # 15+ SQLAlchemy ORM models
│   │   ├── schemas/           # Pydantic validation schemas
│   │   ├── services/          # Business logic services
│   │   ├── middleware/        # Security headers, rate limiting
│   │   ├── tasks/             # Celery tasks (email, export, reminders)
│   │   └── utils/             # Security, S3, caching, pagination
│   ├── alembic/               # Database migrations
│   ├── tests/                 # pytest async tests
│   ├── seed.py                # Demo data seeder
│   ├── Dockerfile             # Multi-stage production build
│   └── requirements.txt
├── frontend/                   # Next.js 14 frontend
│   ├── src/
│   │   ├── app/               # App Router pages
│   │   │   ├── (auth)/        # Login, register
│   │   │   ├── (dashboard)/   # Dashboard, profile, assessments, reviews, settings
│   │   │   └── u/[username]/  # Public profile (SSR + SEO)
│   │   ├── components/
│   │   │   ├── ui/            # Button, Modal, Toast, Avatar, Toggle, Input, Select
│   │   │   ├── layout/        # Sidebar, TopNav
│   │   │   └── profile/       # ProfileHero, SkillsMatrix, ExperienceTimeline, etc.
│   │   ├── hooks/             # useAuth, useProfile, useSkills, useAssessments
│   │   ├── stores/            # Zustand (auth, UI)
│   │   ├── lib/               # API client, utils, validations
│   │   └── types/             # Full TypeScript types
│   ├── Dockerfile             # Multi-stage standalone build
│   └── tailwind.config.ts     # Pravya design system
├── infrastructure/
│   ├── terraform/             # AWS: VPC, ECS, RDS, Redis, S3, CloudFront, WAF
│   └── docker/                # Nginx config
├── .github/workflows/         # CI/CD pipeline
├── docker-compose.yml         # Local development (all services)
└── README.md
```

## Quick Start (Local Development)

### Prerequisites
- Docker & Docker Compose v2+

### 1. Start all services

```bash
# Clone and start
git clone https://github.com/pravya/pravya.git
cd pravya

# Copy env files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local

# Start everything (first run takes 2-3 minutes to build)
docker-compose up -d

# Check all services are healthy
docker-compose ps
```

> **Note**: The frontend runs in dev mode (`npm run dev`) inside Docker.
> It will install dependencies automatically on first start (~1 min).

### 2. Run database migrations & seed

```bash
# Wait for backend to be healthy, then:
# Initialize the database (creates all 33 tables)
docker compose exec backend bash scripts/init-db.sh

# Seed the skills catalog + demo users (required)
docker compose exec backend python -m seed

# Optional: seed extended profile data (publications, awards, etc.)
# Optional: seed extended profile data (publications, awards, etc.)
docker compose exec backend python -m seed_extended
```

### 3. Access the app

| Service         | URL                           |
|-----------------|-------------------------------|
| Frontend        | http://localhost:3000          |
| Backend API     | http://localhost:8000          |
| API Docs        | http://localhost:8000/docs     |
| PostgreSQL      | localhost:5432                 |
| Redis           | localhost:6379                 |
| Elasticsearch   | http://localhost:9200          |

### Demo Login
- Email: `demo@pravya.com` / Password: `DemoPass123!`
- Email: `alex@pravya.com` / Password: `DemoPass123!`

## Development (without Docker)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## API Endpoints (50+)

### Authentication
| Method | Endpoint                  | Description              |
|--------|---------------------------|--------------------------|
| POST   | /api/v1/auth/register     | Register new account     |
| POST   | /api/v1/auth/login        | Login with email/pass    |
| POST   | /api/v1/auth/refresh      | Refresh access token     |
| POST   | /api/v1/auth/logout       | Revoke refresh token     |
| POST   | /api/v1/auth/logout-all   | Logout all devices       |

### Profile
| Method | Endpoint                          | Description              |
|--------|-----------------------------------|--------------------------|
| GET    | /api/v1/profile/me                | Get own profile          |
| PUT    | /api/v1/profile/me                | Update profile           |
| GET    | /api/v1/profile/me/completeness   | Completeness breakdown   |
| POST   | /api/v1/profile/me/photo          | Upload avatar            |
| POST   | /api/v1/profile/me/banner         | Upload banner            |
| GET    | /api/v1/profile/{username}        | Public profile (filtered)|

### Skills (15 endpoints), Experience, Education, Certifications, Portfolio, Assessments, Endorsements, Connections, Search...

See full API documentation at `/docs` when running locally.

## Deployment (AWS)

### Prerequisites
- AWS CLI configured
- Terraform 1.5+
- Domain name configured in Route 53

### Deploy

```bash
cd infrastructure/terraform

# Initialize
terraform init

# Plan
terraform plan -var="environment=production" -var="domain_name=pravya.com"

# Apply
terraform apply -var="environment=production" -var="domain_name=pravya.com"
```

### Post-deployment
1. Set secrets in AWS Secrets Manager (`pravya/production/app`)
2. Run initial migration via ECS exec
3. Seed the skills catalog

## Security Features
- JWT access + refresh token rotation
- bcrypt password hashing (12 rounds)
- Field-level encryption (Fernet)
- Rate limiting (Redis sliding window)
- CORS, HSTS, CSP security headers
- Row-level security in PostgreSQL
- AWS WAF with managed rules
- File upload validation (magic bytes)
- Max active sessions (5)
- Account lockout after failed attempts

## Database Schema (20+ tables)
- `users` — Core user data
- `skills` — Global skills catalog (60+)
- `user_skills` — User-skill junction with scores
- `skill_score_components` — Score breakdown
- `work_experiences` — Employment history
- `education` — Academic background
- `certifications` — Professional certifications
- `portfolio_projects` — Project showcase
- `assessment_attempts` — Test results
- `endorsements` — Skill endorsements
- `peer_reviews` — Code review scores
- `activity_log` — Activity feed
- `profile_privacy_settings` — Privacy controls
- `user_earnings` — Monetization tracking
- `connections` — Professional network
- `oauth_accounts` — Social logins
- `refresh_tokens` — Session management
- `notifications` — In-app notifications
- `saved_searches` — Saved job searches

## License

Proprietary — Pravya Technologies Pvt. Ltd.
