# qy-learning — The Learning Atelier

An original, bilingual (Arabic RTL / English LTR) multi-instructor educational marketplace built as a decoupled Modular Monolith for long-term solo-developer maintainability.

## Stack Overview
- **Backend:** Python 3.12+, Django 5.2 LTS, Django REST Framework 3.15, SimpleJWT (HttpOnly cookie auth + token blacklisting), `drf-spectacular` (OpenAPI 3.0)
- **Database & Async:** PostgreSQL 16, Redis 7, Celery 5.4
- **Frontend:** Next.js 16 (App Router), TypeScript, Tailwind CSS v4, customized `shadcn/ui`, `next-intl`
- **Design Direction:** *The Learning Atelier* — warm editorial canvas, high-contrast ink typography, native Light/Dark modes, and CSS logical-property RTL/LTR support.

---

## Prerequisites
- **Docker Desktop** (with Docker Compose v2)
- **Node.js 22+** and **npm**
- **Git**

---

## 1. Environment Configuration
Copy the example environment file from the repository root and update secrets for local development:

```bash
# Git Bash / Linux / macOS
cp .env.example .env

---

### 3. Update `README.md`

Add the category seeding command and Instructor Studio quick-start to Section 3 and Section 5 of `README.md`.

In **Section 3 (Database Migrations & Administrator Account)**, add right after `createsuperuser`:

```markdown
Seed the default bilingual course categories (idempotent — safe to re-run):

```bash
docker compose exec backend python manage.py seed_categories

In **Section 5 (Running Automated Tests & Quality Checks)**, update the pytest command so it covers all implemented apps:

```markdown
```bash
# Run full test suite with coverage across all backend apps
docker compose exec backend pytest --cov=apps --cov-report=term-missing

# Run linter
docker compose exec backend ruff check apps/ config/

# Validate OpenAPI 3.0 schema (must report 0 errors, 0 warnings)
docker compose exec backend python manage.py spectacular --validate --file /tmp/schema.yml

---

### 4. Final Verification & Git Commit for Milestone 2

Run a full clean pass before committing Milestone 2:

```powershell
# Backend verification
docker compose exec backend ruff check apps/ config/
docker compose exec backend python manage.py spectacular --validate --file /tmp/schema.yml
docker compose exec backend pytest

# Frontend verification
cd frontend
npm run typecheck
npm run build
cd ..

# Commit Milestone 2
git status
git add .
git commit -m "feat: complete Milestone 2 (instructor onboarding, bilingual catalog, course authoring studio)"