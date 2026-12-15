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