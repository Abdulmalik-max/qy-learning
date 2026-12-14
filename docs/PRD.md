# Product Requirements Document (PRD) — qy-learning

## 1. Vision
Build **qy-learning**, an original, premium multi-instructor educational marketplace operating initially from Yemen with a clean path to regional and international expansion. The platform delivers the functional rigor of modern course marketplaces wrapped in a calm, editorial brand experience (*The Learning Atelier*).

## 2. Core User Capabilities (Full Platform Scope)
- **Public Visitors:** Discover courses, browse categories, search/filter, inspect course syllabi, and view instructor profiles in Arabic (RTL) or English (LTR).
- **Students:** Register once, purchase courses, watch video lessons, track completion progress, save courses, earn certificates, and manage their profile.
- **Instructors:** Apply/activate instructor capabilities on an existing account, create and structure courses, upload videos (Cloudflare Stream), and monitor sales, earnings, and analytics.
- **Administrators:** Manage users, approve instructors and courses, oversee payments/payouts, and inspect platform analytics via Django permissions.
- **Members (Future Separate System):** Access curated educational subscription benefits and access entitlements—strictly separate from one-time course purchases and instructor payouts.

## 3. Business & Ethical Guardrails
- Revenue is generated strictly from genuine course sales (platform commission + instructor earnings) and future educational membership subscriptions.
- **Strictly Prohibited:** Network marketing, pyramid structures, downline trees, recruitment commissions, or group-volume rewards.
- **Payment Integration Rule:** Local providers (Cash, ONE Cash, Jawali) will only be integrated after verifying official API documentation, merchant eligibility, and sandbox credentials.

## 4. Milestone 1 Scope (Current)
- Project architecture, governance, and design system documentation.
- Local Docker infrastructure (PostgreSQL, Redis, Django, Celery) and Next.js 16 scaffold.
- Custom UUID-based email-login `User` model (`apps/accounts`).
- Secure cookie-based JWT authentication APIs (`/api/v1/auth/*`) with rotation, blacklisting, CSRF, and rate limiting.
- Branded, bilingual RTL/LTR frontend pages: Register, Login, Password Recovery, Profile, and Protected Learning Workspace.
- Automated backend test suite covering all auth and user invariants.

## 5. Out of Scope for Milestone 1
Courses, enrollments, video hosting/streaming, quizzes, certificates, instructor payouts, membership subscriptions, and payment gateway integrations.