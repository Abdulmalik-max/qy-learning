```markdown
# Database Design — qy-learning

## 1. Core Conventions
- **Engine:** PostgreSQL 16+.
- **Primary Keys:** `UUIDField(primary_key=True, default=uuid.uuid4, editable=False)` on all public-facing entities to prevent sequential ID enumeration.
- **Timestamps:** Shared abstract `TimeStampedModel` (`created_at`, `updated_at`) in `apps/common/models.py`.
- **Monetary Values (Future):** Strictly `DecimalField(max_digits=12, decimal_places=2)` paired with an ISO 4217 currency code (`YER`, `USD`, `SAR`). Never use floats.
- **Integrity:** Enforce uniqueness, check constraints, and foreign-key policies at the database level—not only in serializers.

## 2. Milestone 1 Schema: `accounts_user`
Defined before the initial migration (`AUTH_USER_MODEL = "accounts.User"`):

| Column | Type | Constraints & Notes |
| :--- | :--- | :--- |
| `id` | `UUID` | Primary key, non-editable |
| `email` | `VARCHAR(254)` | Unique, indexed, normalized lowercase; DB functional constraint `UniqueConstraint(Lower("email"))` |
| `password` | `VARCHAR(128)` | Django hashed password |
| `first_name` | `VARCHAR(150)` | Required |
| `last_name` | `VARCHAR(150)` | Required |
| `phone_number` | `VARCHAR(30)` | Optional (`blank=True, default=""`) |
| `profile_picture` | `VARCHAR(255)` | Optional `ImageField` path |
| `preferred_language` | `VARCHAR(10)` | Choices: `ar`, `en`; default `ar` |
| `is_active` | `BOOLEAN` | Default `True` (inactive users blocked from login & refresh) |
| `is_staff` | `BOOLEAN` | Default `False` (admin console access) |
| `is_superuser` | `BOOLEAN` | Default `False` (via `PermissionsMixin`) |
| `date_joined` | `TIMESTAMPTZ` | Default `timezone.now` |
| `updated_at` | `TIMESTAMPTZ` | Auto-updated on save |

### Role Philosophy
- Every active `User` can act as a student immediately.
- Instructor capabilities will attach via a separate `OneToOneField` (`instructors.InstructorProfile`) in Milestone 2—never a mutually exclusive `role` enum.

## 3. Planned Future Domain Tables (Do Not Create Yet)
- `instructors`: `InstructorProfile`, `InstructorApplication`
- `catalog` / `courses`: `Category`, `Course`, `Section`, `Lesson`, `VideoAsset`
- `enrollments` / `learning`: `Enrollment`, `LessonProgress`, `SavedCourse`
- `orders` / `payments` / `payouts`: `Order`, `OrderItem`, `PaymentTransaction`, `WebhookEvent`, `InstructorLedgerEntry`, `PayoutRequest`
- `memberships`: `MembershipPlan`, `MembershipSubscription` (strictly separate from course orders)