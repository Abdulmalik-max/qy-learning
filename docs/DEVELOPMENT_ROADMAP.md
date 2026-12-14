# Development Roadmap — qy-learning

Built incrementally for a solo developer. Each milestone ends with passing automated tests and a review before starting the next.

| Milestone | Scope | Key Deliverables |
| :--- | :--- | :--- |
| **M1 (Current)** | **Foundation, Brand System & Auth** | Governance docs, Docker/Django/Next.js setup, Custom `User`, Cookie-JWT Auth APIs, Branded RTL/LTR Auth & Workspace UI, Auth test suite. |
| **M2** | **Instructor Profiles & Course Authoring** | `instructors` & `courses` apps, instructor onboarding/approval, course/section/lesson CRUD, curriculum editor UI. |
| **M3** | **Public Discovery & Catalog** | Editorial homepage, category pages, search & filtering, course detail pages, instructor public profiles. |
| **M4** | **Video Streaming & Learning Player** | Cloudflare Stream signed uploads & playback, `enrollments` & `learning` apps, distraction-free course player, progress tracking. |
| **M5** | **Orders & Verified Payment Integrations** | `orders` & `payments` apps, server-side checkout, idempotent webhooks for verified providers (Cash, ONE Cash, Jawali) once official docs are confirmed. |
| **M6** | **Reviews, Assessments & Certificates** | Course ratings/reviews, quizzes, verifiable PDF certificates, email notifications. |
| **M7** | **Admin Operations, Payouts & Analytics** | Instructor earnings ledger, payout workflows, admin moderation dashboard, audit logs, reporting. |
| **M8** | **Educational Membership System** | Separate subscription plans and access entitlements (strictly educational benefits; zero MLM/referral mechanics). |