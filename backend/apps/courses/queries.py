from django.db.models import Count, Prefetch, QuerySet, Sum
from django.db.models.functions import Coalesce

from apps.instructors.models import InstructorProfile

from .models import Course, Lesson, Section


def published_courses_queryset() -> QuerySet[Course]:
    """Single source of truth for publicly visible courses."""
    return Course.objects.filter(
        status=Course.Status.PUBLISHED,
        instructor__status=InstructorProfile.Status.APPROVED,
        instructor__user__is_active=True,
        category__is_active=True,
    )


def public_course_list_queryset() -> QuerySet[Course]:
    """Published courses annotated with counts and duration for discovery cards."""
    return (
        published_courses_queryset()
        .select_related("category", "instructor__user")
        .annotate(
            section_count=Count("sections", distinct=True),
            lesson_count=Count("sections__lessons", distinct=True),
            total_duration_seconds=Coalesce(Sum("sections__lessons__duration_seconds"), 0),
        )
    )


def public_course_detail_queryset() -> QuerySet[Course]:
    """Published courses with prefetched ordered curriculum for public detail pages."""
    return public_course_list_queryset().prefetch_related(
        Prefetch(
            "sections",
            queryset=Section.objects.order_by("order").prefetch_related(
                Prefetch("lessons", queryset=Lesson.objects.order_by("order"))
            ),
        )
    )