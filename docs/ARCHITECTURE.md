# System Architecture — qy-learning

## 1. High-Level Topology
`qy-learning` is a **decoupled Modular Monolith**:
- **Frontend (`frontend/`):** Next.js 16 App Router (TypeScript) serving SSR/CSR bilingual pages (`/ar/*`, `/en/*`). Communicates with the backend via typed REST calls with credentials (`credentials: "include"`).
- **Backend (`backend/`):** Django 5.2 LTS + Django REST Framework serving versioned JSON APIs under `/api/v1/` and OpenAPI docs at `/api/docs/`.
- **Primary Database:** PostgreSQL 16+ accessed exclusively through Django ORM.
- **Cache & Message Broker:** Redis 7+ serving DRF throttling caches and Celery task queues.
- **Background Workers:** Celery 5.4+ handling asynchronous jobs (transactional emails in Milestone 1; video webhook processing, certificate rendering, and notifications in later milestones).

## 2. Backend Domain Modularity
All business domains live under `backend/apps/`. Apps are added progressively per milestone:
- **Milestone 1:** `common` (base abstract models, health check, shared utilities), `accounts` (custom User, auth, profile).
- **Future Milestones:** `instructors`, `catalog`, `courses`, `enrollments`, `learning`, `orders`, `payments`, `payouts`, `reviews`, `assessments`, `certificates`, `notifications`, `audit_logs`, `reporting`.

### Layering Inside Each Django App
1. `models.py` — Database schema, constraints, indexes.
2. `services.py` — Transactional business logic (`@transaction.atomic`).
3. `serializers.py` — Input validation and output representation.
4. `views.py` — Thin HTTP controllers delegating to services.
5. `permissions.py` — Object-level and role-based access checks.
6. `tasks.py` — Asynchronous Celery tasks.
7. `tests/` — Automated unit and API integration tests.

## 3. Environment Strategy
Settings are split under `backend/config/settings/`:
- `base.py` — Shared defaults, installed apps, DRF, SimpleJWT, Celery, Spectacular.
- `development.py` — `DEBUG=True`, console email backend, relaxed local CORS.
- `testing.py` — Fast password hasher (MD5/SHA256 only in tests), LocMem email/cache, eager Celery tasks.
- `production.py` — `DEBUG=False`, strict HTTPS/HSTS, `Secure` cookies, Sentry DSN, explicit `ALLOWED_HOSTS`.