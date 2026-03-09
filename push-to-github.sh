#!/bin/bash
# ═══════════════════════════════════════════════════════
# Pravya — Push to GitHub
# ═══════════════════════════════════════════════════════
#
# Usage:
#   chmod +x push-to-github.sh
#   ./push-to-github.sh https://github.com/yourname/pravya.git
#
# Prerequisites:
#   - Git installed
#   - GitHub CLI (gh) installed OR git credentials configured
#   - Create the repo on GitHub first (empty, no README)

set -e

REPO_URL="$1"

if [ -z "$REPO_URL" ]; then
    echo ""
    echo "═══════════════════════════════════════════"
    echo "  Pravya — Push to GitHub"
    echo "═══════════════════════════════════════════"
    echo ""
    echo "Usage: ./push-to-github.sh <GITHUB_REPO_URL>"
    echo ""
    echo "Example:"
    echo "  ./push-to-github.sh https://github.com/yourusername/pravya.git"
    echo ""
    echo "Steps first:"
    echo "  1. Go to https://github.com/new"
    echo "  2. Create a new repo named 'pravya'"
    echo "  3. Do NOT add README, .gitignore, or license"
    echo "  4. Copy the HTTPS URL"
    echo "  5. Run this script with that URL"
    echo ""
    exit 1
fi

echo ""
echo "═══════════════════════════════════════════"
echo "  Pushing Pravya to: $REPO_URL"
echo "═══════════════════════════════════════════"
echo ""

# Initialize git if not already
if [ ! -d ".git" ]; then
    echo "→ Initializing git repository..."
    git init
    echo "  ✓ Git initialized"
else
    echo "→ Git already initialized"
fi

# Set default branch to main
git branch -M main 2>/dev/null || true

# Add all files
echo "→ Staging files..."
git add -A
echo "  ✓ $(git diff --cached --numstat | wc -l | tr -d ' ') files staged"

# Commit
echo "→ Creating initial commit..."
git commit -m "feat: Pravya platform — complete deployment-ready codebase

Full-stack professional networking platform for tech professionals.

Backend (FastAPI):
- 103 API endpoints, 31 ORM models, 33 database tables
- OAuth (GitHub + Google), JWT auth with refresh token rotation
- Onboarding wizard API (6-step), GitHub data import service
- Profile, skills, assessments, endorsements, connections, search
- Extended profile: publications, awards, recommendations, case studies
- Monetization: services, rate card, availability scheduling
- Email verification, password reset, privacy controls
- Rate limiting, security headers, Celery background tasks

Frontend (Next.js 14 + TypeScript):
- 16 pages: auth, onboarding, dashboard, profile, public profile
- OAuth callback handlers (GitHub/Google)
- TanStack Query hooks, Zustand stores, Zod validation
- Tailwind CSS design system, Framer Motion animations

Infrastructure:
- Docker Compose (Postgres 16, Redis 7, Celery)
- Terraform (AWS: VPC, ECS Fargate, RDS, ElastiCache, S3, CloudFront, WAF)
- GitHub Actions CI/CD (lint, test, build, deploy)
- Nginx reverse proxy, multi-stage Dockerfiles

Database: PostgreSQL 16 with 33 tables, JSONB, GIN indexes, RLS, triggers" \
    2>/dev/null || echo "  (nothing new to commit)"

# Add remote
echo "→ Setting remote origin..."
git remote remove origin 2>/dev/null || true
git remote add origin "$REPO_URL"
echo "  ✓ Remote set to $REPO_URL"

# Push
echo "→ Pushing to GitHub..."
git push -u origin main --force
echo ""
echo "═══════════════════════════════════════════"
echo "  ✅ Successfully pushed to GitHub!"
echo "═══════════════════════════════════════════"
echo ""
echo "  Repository: $REPO_URL"
echo "  Branch:     main"
echo ""
echo "  Next steps:"
echo "  1. Go to your repo on GitHub"
echo "  2. Add secrets for CI/CD (Settings → Secrets)"
echo "  3. See DEPLOYMENT-GUIDE.md for full instructions"
echo ""
