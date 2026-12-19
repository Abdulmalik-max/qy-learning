# Project Structure — qy-learning

## Current Repository Layout (Through Milestone 2)

```text
qy-learning/
├── AGENTS.md
├── README.md
├── docker-compose.yml
├── .env.example
├── .gitignore
├── docs/
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── PROJECT_STRUCTURE.md
│   ├── DATABASE.md
│   ├── SECURITY.md
│   ├── DEVELOPMENT_ROADMAP.md
│   ├── BRAND_IDENTITY.md
│   ├── DESIGN_SYSTEM.md
│   ├── UI_UX_GUIDELINES.md
│   └── RTL_LOCALIZATION.md
├── backend/
│   ├── Dockerfile
│   ├── manage.py
│   ├── pyproject.toml
│   ├── requirements/
│   │   ├── base.txt
│   │   ├── development.txt
│   │   └── production.txt
│   ├── config/
│   │   ├── settings/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── development.py
│   │   │   ├── testing.py
│   │   │   └── production.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── celery.py
│   └── apps/
│       ├── common/                  # UUIDModel, TimeStampedModel, /api/v1/health/
│       ├── accounts/                # Custom User, Cookie-JWT Auth, CSRF, Celery reset
│       ├── instructors/             # InstructorProfile, onboarding, admin review
│       ├── catalog/                 # Bilingual Category taxonomy & seed_categories
│       └── courses/                 # Course, Section, Lesson, Studio & Admin APIs
└── frontend/
    ├── package.json
    ├── next.config.ts
    ├── messages/
    │   ├── ar.json
    │   └── en.json
    └── src/
        ├── app/
        │   └── [locale]/
        │       ├── (auth)/          # login, register, forgot-password, reset-password
        │       ├── (workspace)/     # dashboard, profile (learner desk)
        │       ├── (studio)/        # Instructor Studio: apply, courses list, new, [id]
        │       ├── layout.tsx
        │       └── page.tsx
        ├── components/
        │   ├── ui/                  # Customized Atelier primitives (Button, Input, Textarea, Badge, Card, Alert)
        │   └── layout/              # LocaleSwitcher, ThemeToggle
        ├── features/
        │   ├── auth/                # AuthProvider & useAuth
        │   └── studio/              # CourseStatusBadge, CourseBasicsForm, CurriculumBuilder
        ├── i18n/                    # routing, request, navigation
        ├── lib/                     # apiFetch (CSRF + 401 refresh), cn()
        ├── services/                # auth, instructor, catalog, studio API services
        ├── styles/                  # globals.css (Light/Dark Atelier tokens)
        └── types/                   # auth, instructor, catalog, course TypeScript types