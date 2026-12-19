import uuid
from decimal import Decimal

from django.db import transaction
from django.db.models import Max
from django.utils import timezone
from django.utils.text import slugify
from rest_framework.exceptions import PermissionDenied, ValidationError

from apps.catalog.models import Category
from apps.common.cache import invalidate_public_catalog_cache
from apps.instructors.models import InstructorProfile

from .models import Course, Lesson, Section


def _generate_unique_course_slug(title: str) -> str:
    """Build a unique ASCII slug with a short UUID fallback for Arabic-only titles."""
    base = slugify(title)[:180]
    if not base:
        base = f"course-{uuid.uuid4().hex[:8]}"

    candidate = base
    while Course.objects.filter(slug=candidate).exists():
        candidate = f"{base[:185]}-{uuid.uuid4().hex[:6]}"
    return candidate


@transaction.atomic
def create_course(
    *,
    instructor: InstructorProfile,
    category: Category,
    title: str,
    subtitle: str = "",
    description: str = "",
    learning_outcomes: list[str] | None = None,
    requirements: list[str] | None = None,
    language: str = Course.Language.ARABIC,
    level: str = Course.Level.ALL_LEVELS,
    price: Decimal = Decimal("0.00"),
    currency: str = Course.Currency.USD,
    is_free: bool = False,
) -> Course:
    """Create a new course in draft status for an approved instructor."""
    if not instructor.is_approved:
        raise PermissionDenied("Only approved instructors can create courses.")
    if not category.is_active:
        raise ValidationError({"category": ["Selected category is not active."]})

    cleaned_title = title.strip()
    if not cleaned_title:
        raise ValidationError({"title": ["Course title is required."]})

    if price < Decimal("0.00"):
        raise ValidationError({"price": ["Price cannot be negative."]})

    effective_price = Decimal("0.00") if is_free else price

    return Course.objects.create(
        instructor=instructor,
        category=category,
        title=cleaned_title,
        slug=_generate_unique_course_slug(cleaned_title),
        subtitle=subtitle.strip(),
        description=description.strip(),
        learning_outcomes=learning_outcomes or [],
        requirements=requirements or [],
        language=language,
        level=level,
        price=effective_price,
        currency=currency,
        is_free=is_free,
        status=Course.Status.DRAFT,
    )


@transaction.atomic
def update_course(course: Course, **updates) -> Course:
    """Update editable course fields while preserving pricing and status invariants."""
    locked = Course.objects.select_for_update().get(pk=course.pk)
    if locked.status == Course.Status.ARCHIVED:
        raise ValidationError({"detail": "Archived courses cannot be edited."})

    next_is_free = updates.get("is_free", locked.is_free)
    next_price = updates.get("price", locked.price)

    if next_price < Decimal("0.00"):
        raise ValidationError({"price": ["Price cannot be negative."]})
    if next_is_free:
        updates["price"] = Decimal("0.00")

    allowed_fields = {
        "category",
        "title",
        "subtitle",
        "description",
        "learning_outcomes",
        "requirements",
        "language",
        "level",
        "thumbnail",
        "price",
        "currency",
        "is_free",
    }

    updated_fields = ["updated_at"]
    for field, value in updates.items():
        if field not in allowed_fields:
            continue
        if isinstance(value, str) and field in {"title", "subtitle", "description"}:
            value = value.strip()
        setattr(locked, field, value)
        updated_fields.append(field)

    locked.save(update_fields=updated_fields)
    if locked.status == Course.Status.PUBLISHED:
        invalidate_public_catalog_cache()
    return locked


@transaction.atomic
def delete_course(course: Course) -> None:
    """Allow hard deletion only for draft or rejected courses."""
    locked = Course.objects.select_for_update().get(pk=course.pk)
    if locked.status not in {Course.Status.DRAFT, Course.Status.REJECTED}:
        raise ValidationError(
            {"detail": "Only draft or rejected courses can be deleted. Archive published courses."}
        )
    locked.delete()


def evaluate_course_readiness(course: Course) -> list[str]:
    """Return a list of missing readiness requirements before submission for review."""
    missing: list[str] = []
    if not course.title.strip():
        missing.append("Course title is required.")
    if not course.subtitle.strip():
        missing.append("Course subtitle is required.")
    if len(course.description.strip()) < 30:
        missing.append("Course description must be at least 30 characters.")
    if not course.category.is_active:
        missing.append("Course must belong to an active category.")

    section_count = course.sections.count()
    if section_count < 1:
        missing.append("Course must have at least one section.")

    lesson_count = Lesson.objects.filter(section__course=course).count()
    if lesson_count < 1:
        missing.append("Course must have at least one lesson.")

    return missing


@transaction.atomic
def submit_course_for_review(course: Course) -> Course:
    """Validate course readiness and transition draft/rejected course to pending_review."""
    locked = Course.objects.select_for_update().get(pk=course.pk)
    if locked.status not in {Course.Status.DRAFT, Course.Status.REJECTED}:
        raise ValidationError(
            {"detail": "Only draft or rejected courses can be submitted for review."}
        )

    missing = evaluate_course_readiness(locked)
    if missing:
        raise ValidationError({"readiness": missing})

    locked.status = Course.Status.PENDING_REVIEW
    locked.rejection_reason = ""
    locked.save(update_fields=["status", "rejection_reason", "updated_at"])
    return locked


@transaction.atomic
def review_course(
    *,
    course: Course,
    decision: str,
    rejection_reason: str = "",
) -> Course:
    """Apply an administrator moderation decision to a course."""
    locked = Course.objects.select_for_update().get(pk=course.pk)

    if decision == "approve":
        if locked.status != Course.Status.PENDING_REVIEW:
            raise ValidationError(
                {"detail": "Only courses in pending_review status can be approved."}
            )
        locked.status = Course.Status.PUBLISHED
        locked.rejection_reason = ""
        if locked.published_at is None:
            locked.published_at = timezone.now()
    elif decision == "reject":
        if locked.status != Course.Status.PENDING_REVIEW:
            raise ValidationError(
                {"detail": "Only courses in pending_review status can be rejected."}
            )
        cleaned_reason = rejection_reason.strip()
        if not cleaned_reason:
            raise ValidationError(
                {"rejection_reason": ["A rejection reason is required when rejecting a course."]}
            )
        locked.status = Course.Status.REJECTED
        locked.rejection_reason = cleaned_reason
    elif decision == "archive":
        locked.status = Course.Status.ARCHIVED
    else:
        raise ValidationError({"decision": ["Unsupported moderation decision."]})

    locked.save(update_fields=["status", "rejection_reason", "published_at", "updated_at"])
    invalidate_public_catalog_cache()
    return locked


@transaction.atomic
def create_section(*, course: Course, title: str, description: str = "") -> Section:
    """Append a new section to the end of a course's curriculum."""
    Course.objects.select_for_update().get(pk=course.pk)
    cleaned_title = title.strip()
    if not cleaned_title:
        raise ValidationError({"title": ["Section title is required."]})

    max_order = course.sections.aggregate(max_val=Max("order"))["max_val"] or 0
    return Section.objects.create(
        course=course,
        title=cleaned_title,
        description=description.strip(),
        order=max_order + 1,
    )


@transaction.atomic
def delete_section(section: Section) -> None:
    """Delete a section and compact remaining section orders to 1..N."""
    course = Course.objects.select_for_update().get(pk=section.course_id)
    section.delete()

    remaining = list(course.sections.order_by("order", "created_at"))
    for idx, item in enumerate(remaining, start=1):
        if item.order != idx:
            item.order = idx
            item.save(update_fields=["order", "updated_at"])


@transaction.atomic
def reorder_sections(course: Course, ordered_ids: list[uuid.UUID]) -> list[Section]:
    """Atomically reorder all sections of a course using deferrable uniqueness."""
    Course.objects.select_for_update().get(pk=course.pk)
    existing_sections = {sec.id: sec for sec in course.sections.all()}

    if len(ordered_ids) != len(existing_sections) or set(ordered_ids) != set(existing_sections):
        raise ValidationError(
            {
                "ordered_ids": [
                    "ordered_ids must contain every section ID of this course exactly once."
                ]
            }
        )

    reordered: list[Section] = []
    for idx, sec_id in enumerate(ordered_ids, start=1):
        sec = existing_sections[sec_id]
        sec.order = idx
        sec.save(update_fields=["order", "updated_at"])
        reordered.append(sec)

    return reordered


@transaction.atomic
def create_lesson(
    *,
    section: Section,
    title: str,
    lesson_type: str = Lesson.LessonType.ARTICLE,
    content: str = "",
    is_preview: bool = False,
    duration_seconds: int = 0,
) -> Lesson:
    """Append a new lesson to the end of a section."""
    Section.objects.select_for_update().get(pk=section.pk)
    cleaned_title = title.strip()
    if not cleaned_title:
        raise ValidationError({"title": ["Lesson title is required."]})

    max_order = section.lessons.aggregate(max_val=Max("order"))["max_val"] or 0
    return Lesson.objects.create(
        section=section,
        title=cleaned_title,
        lesson_type=lesson_type,
        content=content,
        is_preview=is_preview,
        duration_seconds=duration_seconds,
        order=max_order + 1,
    )


@transaction.atomic
def delete_lesson(lesson: Lesson) -> None:
    """Delete a lesson and compact remaining lesson orders to 1..N."""
    section = Section.objects.select_for_update().get(pk=lesson.section_id)
    lesson.delete()

    remaining = list(section.lessons.order_by("order", "created_at"))
    for idx, item in enumerate(remaining, start=1):
        if item.order != idx:
            item.order = idx
            item.save(update_fields=["order", "updated_at"])


@transaction.atomic
def reorder_lessons(section: Section, ordered_ids: list[uuid.UUID]) -> list[Lesson]:
    """Atomically reorder all lessons of a section using deferrable uniqueness."""
    Section.objects.select_for_update().get(pk=section.pk)
    existing_lessons = {les.id: les for les in section.lessons.all()}

    if len(ordered_ids) != len(existing_lessons) or set(ordered_ids) != set(existing_lessons):
        raise ValidationError(
            {
                "ordered_ids": [
                    "ordered_ids must contain every lesson ID of this section exactly once."
                ]
            }
        )

    reordered: list[Lesson] = []
    for idx, les_id in enumerate(ordered_ids, start=1):
        les = existing_lessons[les_id]
        les.order = idx
        les.save(update_fields=["order", "updated_at"])
        reordered.append(les)

    return reordered