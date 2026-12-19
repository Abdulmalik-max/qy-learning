# Database Design — qy-learning

## 1. Core Conventions
- **Engine:** PostgreSQL 16+.
- **Primary Keys:** `UUIDField(primary_key=True, default=uuid.uuid4, editable=False)` on all public-facing entities to prevent sequential ID enumeration.
- **Timestamps:** Shared abstract `TimeStampedModel` (`created_at`, `updated_at`) in `apps/common/models.py`.
- **Monetary Values:** Strictly `DecimalField(max_digits=12, decimal_places=2)` paired with an ISO 4217 currency code (`USD`, `YER`, `SAR`). Never use floats.
- **Integrity:** Enforce uniqueness, check constraints, and foreign-key policies at the database level—not only in serializers.

---

## 2. Implemented Schema (Milestones 1 & 2)

### A. `accounts_user` (Milestone 1)
Defined before the initial migration (`AUTH_USER_MODEL = "accounts.User"`):

| Column | Type | Constraints & Notes |
| :--- | :--- | :--- |
| `id` | `UUID` | Primary key, non-editable |
| `email` | `VARCHAR(254)` | Unique, indexed, normalized lowercase; DB constraint `UniqueConstraint(Lower("email"))` |
| `password` | `VARCHAR(128)` | Django hashed password |
| `first_name` / `last_name` | `VARCHAR(150)` | Required |
| `phone_number` | `VARCHAR(30)` | Optional (`blank=True, default=""`), regex-validated |
| `profile_picture` | `VARCHAR(255)` | Optional `ImageField` (max 2 MB, jpg/jpeg/png/webp) |
| `preferred_language` | `VARCHAR(10)` | Choices: `ar`, `en`; default `ar` |
| `is_active` / `is_staff` / `is_superuser` | `BOOLEAN` | Built-in Django permissions; inactive users blocked from login & refresh |
| `date_joined` / `updated_at` | `TIMESTAMPTZ` | Account creation & update timestamps |

### B. `instructors_instructorprofile` (Milestone 2)
Non-exclusive instructor capability attached via `OneToOneField` to `accounts_user` (`on_delete=PROTECT`). Every instructor remains a regular learner.

| Column | Type | Constraints & Notes |
| :--- | :--- | :--- |
| `id` | `UUID` | Primary key |
| `user_id` | `UUID` | Unique FK -> `accounts_user` (`PROTECT`) |
| `headline` | `VARCHAR(160)` | Required professional title |
| `bio` | `TEXT` | Required background & teaching philosophy |
| `expertise` | `VARCHAR(255)` | Primary teaching domains |
| `website_url` | `VARCHAR(200)` | Optional URL |
| `status` | `VARCHAR(20)` | Indexed choices: `pending`, `approved`, `rejected`, `suspended` (default `pending`) |
| `reviewed_by_id` | `UUID` | Nullable FK -> `accounts_user` (`SET_NULL`) |
| `reviewed_at` | `TIMESTAMPTZ` | Nullable moderation timestamp |
| `rejection_reason` | `TEXT` | Actionable feedback when rejected |

### C. `catalog_category` (Milestone 2)
Bilingual course category taxonomy managed by administrators (`seed_categories` provides 6 idempotent defaults).

| Column | Type | Constraints & Notes |
| :--- | :--- | :--- |
| `id` | `UUID` | Primary key |
| `slug` | `VARCHAR(120)` | Unique URL-safe canonical identifier |
| `name_ar` / `name_en` | `VARCHAR(120)` | Unique bilingual display names |
| `description_ar` / `description_en` | `TEXT` | Optional localized summaries |
| `is_active` | `BOOLEAN` | Indexed; soft-hides deprecated categories |
| `display_order` | `INTEGER` | Positive integer editorial ordering |

### D. `courses_course`, `courses_section`, `courses_lesson` (Milestone 2)
- **`courses_course`:**
  - `id` (UUID PK), `instructor_id` (FK -> `instructors_instructorprofile`, `PROTECT`), `category_id` (FK -> `catalog_category`, `PROTECT`).
  - Metadata: `title` (`180`), `slug` (unique, English/Arabic-safe), `subtitle` (`240`), `description`, `learning_outcomes` (`JSONField`), `requirements` (`JSONField`), `language` (`ar`/`en`), `level` (`beginner`/`intermediate`/`advanced`/`all_levels`), `thumbnail` (max 3 MB).
  - Pricing: `price` (`DecimalField(12, 2)`), `currency` (`USD`/`YER`/`SAR`), `is_free` (`BooleanField`).
  - Workflow: `status` (`draft`, `pending_review`, `published`, `rejected`, `archived`), `rejection_reason`, `published_at`.
  - **DB Constraints:**
    - `course_price_non_negative`: `CheckConstraint(price >= 0.00)`
    - `course_free_must_be_zero_price`: `CheckConstraint(is_free=False OR price == 0.00)`
- **`courses_section`:**
  - `id` (UUID PK), `course_id` (FK -> `courses_course`, `CASCADE`), `title`, `description`, `order` (`PositiveIntegerField`).
  - **DB Constraint:** `unique_section_order_per_course` (`UniqueConstraint(fields=["course", "order"], deferrable=Deferrable.DEFERRED)`).
- **`courses_lesson`:**
  - `id` (UUID PK), `section_id` (FK -> `courses_section`, `CASCADE`), `title`, `lesson_type` (`video`/`article`), `content`, `is_preview`, `duration_seconds`, `order`.
  - **DB Constraint:** `unique_lesson_order_per_section` (`UniqueConstraint(fields=["section", "order"], deferrable=Deferrable.DEFERRED)`).

---

## 3. Planned Future Domain Tables (Do Not Create Yet)
- `enrollments` / `learning`: `Enrollment`, `LessonProgress`, `SavedCourse`, `VideoAsset` (Cloudflare Stream)
- `orders` / `payments` / `payouts`: `Order`, `OrderItem`, `PaymentTransaction`, `WebhookEvent`, `InstructorLedgerEntry`, `PayoutRequest`
- `reviews` / `assessments` / `certificates` / `notifications`: `CourseReview`, `Quiz`, `Certificate`, `Notification`
- `memberships`: `MembershipPlan`, `MembershipSubscription` (strictly separate from course orders)