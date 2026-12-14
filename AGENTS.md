# AGENTS.md — qy-learning Engineering & Governance Rules

## 1. Project Identity
- **Name:** `qy-learning`
- **Type:** Multi-instructor educational marketplace (Yemen-first, international-ready).
- **Team Size:** Solo developer. Optimize for clarity, low operational overhead, and long-term maintainability.

## 2. Locked Technology Stack
Never silently replace or add core technologies without explicit approval:
- **Backend:** Python 3.12+, Django 5.2 LTS, Django REST Framework 3.15+, `djangorestframework-simplejwt`, `drf-spectacular`.
- **Database:** PostgreSQL 16+ via Django ORM.
- **Async & Cache:** Redis 7+, Celery 5.4+.
- **Frontend:** Next.js 16 (App Router), TypeScript, Tailwind CSS v4, customized `shadcn/ui`, `next-intl`.
- **Video (Future):** Cloudflare Stream.
- **Monitoring (Future):** Sentry.
- **Deployment:** Docker Compose (local), managed hosting (production). No Kubernetes, no microservices.

## 3. Architectural Boundaries
- **Modular Monolith:** Separate Django apps under `backend/apps/` by domain. Create apps progressively—never scaffold empty placeholder apps.
- **Service Layer:** Keep DRF views thin. Put business logic in `services.py` and wrap multi-step writes in `django.db.transaction.atomic()`.
- **Decoupled API:** Frontend communicates with Django strictly via `/api/v1/` REST endpoints.
- **Money & Transactions:** Always use `DecimalField` for monetary values. Keep course purchases, membership subscriptions, and instructor payouts as strictly separate domain models.
- **Prohibited Models:** Never implement MLM, pyramid schemes, downline trees, recruitment commissions, or fake payment integrations.

## 4. Security Non-Negotiables
- Never store JWT access or refresh tokens in `localStorage` or `sessionStorage`. Use `HttpOnly` cookies with CSRF protection.
- Never commit secrets, API keys, or `.env` files. Maintain `.env.example`.
- Enforce authentication, permissions, and object-level authorization server-side; never rely on frontend route guards alone.
- Apply Redis-backed rate limiting to all sensitive auth endpoints.

## 5. UI/UX & Localization Rules
- **Brand Direction:** *The Learning Atelier* — warm editorial aesthetic. Never copy Udemy's layout, palette, or default `shadcn/ui` styling.
- **True RTL/LTR:** Use CSS logical properties (`ms-*`, `me-*`, `ps-*`, `pe-*`, `start-*`, `end-*`, `text-start`). Never fake RTL with global `text-right` hacks.
- **Bilingual Readiness:** All user-facing strings must live in `frontend/messages/ar.json` and `frontend/messages/en.json`.

## 6. Milestone & Testing Discipline
- Work on one approved milestone and checkpoint at a time.
- Never overwrite working code without explaining why.
- Write automated tests (`pytest-django`) for every backend feature and run them before marking any checkpoint complete.
- Never claim a feature works unless verified by tests.