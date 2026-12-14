# Project Structure — qy-learning

## Milestone 1 Repository Layout

```text
qy-learning/
├── AGENTS.md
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
│       ├── common/
│       │   ├── models.py
│       │   ├── views.py
│       │   └── urls.py
│       └── accounts/
│           ├── models.py
│           ├── managers.py
│           ├── authentication.py
│           ├── serializers.py
│           ├── services.py
│           ├── tasks.py
│           ├── views.py
│           ├── urls.py
│           ├── admin.py
│           └── tests/
└── frontend/
    ├── package.json
    ├── next.config.ts
    ├── messages/
    │   ├── ar.json
    │   └── en.json
    └── src/
        ├── app/
        │   └── [locale]/
        │       ├── (auth)/
        │       │   ├── login/
        │       │   ├── register/
        │       │   ├── forgot-password/
        │       │   └── reset-password/
        │       ├── (workspace)/
        │       │   ├── dashboard/
        │       │   └── profile/
        │       ├── layout.tsx
        │       └── page.tsx
        ├── components/
        │   ├── ui/
        │   └── layout/
        ├── features/
        │   └── auth/
        ├── hooks/
        ├── i18n/
        ├── lib/
        ├── services/
        ├── styles/
        └── types/