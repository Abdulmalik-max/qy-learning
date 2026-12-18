from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from rest_framework.exceptions import PermissionDenied, ValidationError

from apps.catalog.models import Category
from apps.courses.models import Course, Lesson
from apps.courses.services import (
    create_course,
    create_lesson,
    create_section,
    delete_course,
    delete_lesson,
    delete_section,
    reorder_lessons,
    reorder_sections,
    review_course,
    submit_course_for_review,
)
from apps.instructors.models import InstructorProfile

User = get_user_model()


@pytest.fixture
def approved_instructor(db):
    user = User.objects.create_user(
        email="author@qylearning.com",
        password="StrongPassword!2026",
        first_name="Nabil",
        last_name="Saeed",
    )
    return InstructorProfile.objects.create(
        user=user,
        headline="Backend Architect",
        bio="Building maintainable Python and Django systems.",
        expertise="Django, PostgreSQL",
        status=InstructorProfile.Status.APPROVED,
    )


@pytest.fixture
def category(db):
    return Category.objects.create(
        slug="software-engineering",
        name_en="Software Engineering",
        name_ar="هندسة البرمجيات",
    )


@pytest.mark.django_db
class TestCourseModelsAndConstraints:
    def test_create_course_generates_unique_slugs_for_english_and_arabic_titles(
        self, approved_instructor, category
    ):
        first = create_course(
            instructor=approved_instructor,
            category=category,
            title="Django Modular Monoliths",
            price=Decimal("49.00"),
        )
        second = create_course(
            instructor=approved_instructor,
            category=category,
            title="Django Modular Monoliths",
            price=Decimal("49.00"),
        )
        arabic = create_course(
            instructor=approved_instructor,
            category=category,
            title="هندسة البرمجيات الحديثة",
            is_free=True,
            price=Decimal("99.00"),
        )

        assert first.slug == "django-modular-monoliths"
        assert second.slug != first.slug
        assert arabic.slug.startswith("course-")
        assert arabic.price == Decimal("0.00")
        assert arabic.is_free is True

    def test_unapproved_instructor_cannot_create_course(self, category):
        user = User.objects.create_user(
            email="pending.inst@qylearning.com",
            password="StrongPassword!2026",
            first_name="Pending",
            last_name="Teacher",
        )
        pending = InstructorProfile.objects.create(
            user=user,
            headline="New Teacher",
            bio="Waiting for administrator approval.",
            expertise="Design",
            status=InstructorProfile.Status.PENDING,
        )

        with pytest.raises(PermissionDenied):
            create_course(
                instructor=pending,
                category=category,
                title="Unauthorized Course",
            )

    def test_db_check_constraints_reject_negative_or_nonzero_free_price(
        self, approved_instructor, category
    ):
        with pytest.raises(IntegrityError):
            with transaction.atomic():
                Course.objects.create(
                    instructor=approved_instructor,
                    category=category,
                    title="Negative Price",
                    slug="negative-price",
                    price=Decimal("-5.00"),
                )

        with pytest.raises(IntegrityError):
            with transaction.atomic():
                Course.objects.create(
                    instructor=approved_instructor,
                    category=category,
                    title="Invalid Free Price",
                    slug="invalid-free-price",
                    is_free=True,
                    price=Decimal("10.00"),
                )


@pytest.mark.django_db
class TestCurriculumOrderingAndWorkflow:
    def test_section_and_lesson_creation_reordering_and_compaction(
        self, approved_instructor, category
    ):
        course = create_course(
            instructor=approved_instructor,
            category=category,
            title="PostgreSQL Deep Dive",
        )
        sec1 = create_section(course=course, title="Foundations")
        sec2 = create_section(course=course, title="Indexing")
        sec3 = create_section(course=course, title="Transactions")
        assert [sec1.order, sec2.order, sec3.order] == [1, 2, 3]

        # Reorder sections atomically (relies on deferrable unique constraint)
        reordered = reorder_sections(course, [sec3.id, sec1.id, sec2.id])
        assert [s.id for s in reordered] == [sec3.id, sec1.id, sec2.id]
        assert [s.order for s in reordered] == [1, 2, 3]

        # Deleting middle section compacts remaining orders to 1, 2
        delete_section(sec1)
        remaining_sections = list(course.sections.order_by("order"))
        assert [(s.id, s.order) for s in remaining_sections] == [
            (sec3.id, 1),
            (sec2.id, 2),
        ]

        # Lesson ordering, reordering, and compaction
        les1 = create_lesson(section=sec3, title="ACID Properties", is_preview=True)
        les2 = create_lesson(
            section=sec3,
            title="Isolation Levels",
            lesson_type=Lesson.LessonType.VIDEO,
        )
        assert [les1.order, les2.order] == [1, 2]

        reordered_lessons = reorder_lessons(sec3, [les2.id, les1.id])
        assert [(les.id, les.order) for les in reordered_lessons] == [
            (les2.id, 1),
            (les1.id, 2),
        ]

        delete_lesson(les2)
        remaining_lessons = list(sec3.lessons.order_by("order"))
        assert [(les.id, les.order) for les in remaining_lessons] == [(les1.id, 1)]

    def test_readiness_submission_review_and_delete_protection(
        self, approved_instructor, category
    ):
        course = create_course(
            instructor=approved_instructor,
            category=category,
            title="Editorial UI Design",
            subtitle="Design calm bilingual interfaces.",
            description="A comprehensive workshop on typography, spacing, and RTL systems.",
        )

        # Missing sections/lessons -> readiness validation fails
        with pytest.raises(ValidationError) as exc:
            submit_course_for_review(course)
        assert "readiness" in exc.value.detail

        section = create_section(course=course, title="Design Tokens")
        create_lesson(section=section, title="Color Systems", content="Warm canvas tokens.")

        submitted = submit_course_for_review(course)
        assert submitted.status == Course.Status.PENDING_REVIEW

        # Reject requires a reason
        with pytest.raises(ValidationError):
            review_course(course=submitted, decision="reject", rejection_reason="")

        rejected = review_course(
            course=submitted,
            decision="reject",
            rejection_reason="Add at least one more lesson.",
        )
        assert rejected.status == Course.Status.REJECTED

        # Resubmit and approve
        resubmitted = submit_course_for_review(rejected)
        published = review_course(course=resubmitted, decision="approve")
        assert published.status == Course.Status.PUBLISHED
        assert published.published_at is not None

        # Published courses cannot be hard-deleted
        with pytest.raises(ValidationError):
            delete_course(published)