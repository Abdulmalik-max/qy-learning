import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.catalog.models import Category
from apps.courses.models import Course, Lesson, Section
from apps.courses.services import create_course, create_lesson, create_section
from apps.instructors.models import InstructorProfile

User = get_user_model()


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def category(db):
    return Category.objects.create(
        slug="backend-systems",
        name_en="Backend Systems",
        name_ar="الأنظمة الخلفية",
    )


@pytest.fixture
def instructor_a(db):
    user = User.objects.create_user(
        email="inst.a@qylearning.com",
        password="StrongPassword!2026",
        first_name="Tariq",
        last_name="A",
    )
    return InstructorProfile.objects.create(
        user=user,
        headline="Django Architect",
        bio="Building maintainable modular monoliths in Python.",
        expertise="Django",
        status=InstructorProfile.Status.APPROVED,
    )


@pytest.fixture
def instructor_b(db):
    user = User.objects.create_user(
        email="inst.b@qylearning.com",
        password="StrongPassword!2026",
        first_name="Salma",
        last_name="B",
    )
    return InstructorProfile.objects.create(
        user=user,
        headline="Frontend Lead",
        bio="Designing accessible bilingual Next.js interfaces.",
        expertise="Next.js",
        status=InstructorProfile.Status.APPROVED,
    )


@pytest.fixture
def pending_instructor(db):
    user = User.objects.create_user(
        email="pending.course@qylearning.com",
        password="StrongPassword!2026",
        first_name="Pending",
        last_name="User",
    )
    return InstructorProfile.objects.create(
        user=user,
        headline="Aspiring Teacher",
        bio="Waiting for administrator review.",
        expertise="Python",
        status=InstructorProfile.Status.PENDING,
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email="admin.courses@qylearning.com",
        password="AdminPassword!2026",
        first_name="Mod",
        last_name="Admin",
    )


@pytest.mark.django_db
class TestStudioCourseAuthoringAPI:
    def test_pending_instructor_cannot_access_studio_courses(self, pending_instructor, category):
        client = APIClient()
        client.force_authenticate(user=pending_instructor.user)

        list_res = client.get(reverse("studio-courses"))
        assert list_res.status_code == status.HTTP_403_FORBIDDEN

        create_res = client.post(
            reverse("studio-courses"),
            {"category": str(category.id), "title": "Blocked Course"},
            format="json",
        )
        assert create_res.status_code == status.HTTP_403_FORBIDDEN

    def test_create_list_update_and_prevent_status_mass_assignment(
        self, instructor_a, instructor_b, category
    ):
        # Create a course owned by instructor_b to verify strict list scoping
        create_course(instructor=instructor_b, category=category, title="Other Instructor Course")

        client = APIClient()
        client.force_authenticate(user=instructor_a.user)

        create_res = client.post(
            reverse("studio-courses"),
            {
                "category": str(category.id),
                "title": "Clean Django Architecture",
                "subtitle": "Modular monoliths for solo engineers.",
                "description": "Learn to design maintainable Django applications step by step.",
                "learning_outcomes": ["Design modular apps", "Write fast pytest suites"],
                "price": "39.50",
                "currency": "USD",
            },
            format="json",
        )
        assert create_res.status_code == status.HTTP_201_CREATED
        assert create_res.data["status"] == Course.Status.DRAFT
        assert create_res.data["price"] == "39.50"
        assert len(create_res.data["readiness_issues"]) == 2  # missing section & lesson
        course_id = create_res.data["id"]

        # List endpoint returns only instructor_a's courses
        list_res = client.get(reverse("studio-courses"))
        assert list_res.status_code == status.HTTP_200_OK
        assert len(list_res.data) == 1
        assert list_res.data[0]["id"] == course_id

        # PATCH cannot tamper with status; setting is_free=True zeroes price
        patch_res = client.patch(
            reverse("studio-course-detail", kwargs={"pk": course_id}),
            {"is_free": True, "status": "published"},
            format="json",
        )
        assert patch_res.status_code == status.HTTP_200_OK
        assert patch_res.data["is_free"] is True
        assert patch_res.data["price"] == "0.00"
        assert patch_res.data["status"] == Course.Status.DRAFT

    def test_curriculum_crud_and_atomic_reordering(self, instructor_a, category):
        course = create_course(
            instructor=instructor_a,
            category=category,
            title="Testing in Django",
            subtitle="Reliable automated tests.",
            description="Write fast unit, API, and security tests using pytest-django.",
        )
        client = APIClient()
        client.force_authenticate(user=instructor_a.user)

        sec1 = client.post(
            reverse("studio-section-create", kwargs={"course_pk": course.id}),
            {"title": "Section One"},
            format="json",
        )
        sec2 = client.post(
            reverse("studio-section-create", kwargs={"course_pk": course.id}),
            {"title": "Section Two"},
            format="json",
        )
        assert sec1.status_code == status.HTTP_201_CREATED
        assert sec2.status_code == status.HTTP_201_CREATED
        sec1_id, sec2_id = sec1.data["id"], sec2.data["id"]

        # Reorder sections: [sec2, sec1]
        reorder_sec = client.post(
            reverse("studio-section-reorder", kwargs={"course_pk": course.id}),
            {"ordered_ids": [sec2_id, sec1_id]},
            format="json",
        )
        assert reorder_sec.status_code == status.HTTP_200_OK
        assert [s["id"] for s in reorder_sec.data] == [sec2_id, sec1_id]

        # Add two lessons to sec2 and reorder them
        les1 = client.post(
            reverse(
                "studio-lesson-create",
                kwargs={"course_pk": course.id, "section_pk": sec2_id},
            ),
            {"title": "Intro Lesson", "is_preview": True, "content": "Welcome!"},
            format="json",
        )
        les2 = client.post(
            reverse(
                "studio-lesson-create",
                kwargs={"course_pk": course.id, "section_pk": sec2_id},
            ),
            {"title": "Deep Dive", "lesson_type": "video", "duration_seconds": 420},
            format="json",
        )
        assert les1.status_code == status.HTTP_201_CREATED
        assert les2.status_code == status.HTTP_201_CREATED
        les1_id, les2_id = les1.data["id"], les2.data["id"]

        reorder_les = client.post(
            reverse(
                "studio-lesson-reorder",
                kwargs={"course_pk": course.id, "section_pk": sec2_id},
            ),
            {"ordered_ids": [les2_id, les1_id]},
            format="json",
        )
        assert reorder_les.status_code == status.HTTP_200_OK
        assert [item["id"] for item in reorder_les.data] == [les2_id, les1_id]

        # Update and delete lesson
        patch_les = client.patch(
            reverse(
                "studio-lesson-detail",
                kwargs={"course_pk": course.id, "lesson_pk": les1_id},
            ),
            {"title": "Updated Intro"},
            format="json",
        )
        assert patch_les.status_code == status.HTTP_200_OK
        assert patch_les.data["title"] == "Updated Intro"

        del_les = client.delete(
            reverse(
                "studio-lesson-detail",
                kwargs={"course_pk": course.id, "lesson_pk": les2_id},
            )
        )
        assert del_les.status_code == status.HTTP_204_NO_CONTENT
        assert Lesson.objects.filter(section_id=sec2_id).count() == 1

        # Delete sec1 and verify remaining section compacted to order 1
        del_sec = client.delete(
            reverse(
                "studio-section-detail",
                kwargs={"course_pk": course.id, "section_pk": sec1_id},
            )
        )
        assert del_sec.status_code == status.HTTP_204_NO_CONTENT
        assert Section.objects.get(pk=sec2_id).order == 1


@pytest.mark.django_db
class TestCourseOwnershipIDORSecurity:
    def test_instructor_cannot_access_or_modify_another_instructors_course_or_curriculum(
        self, instructor_a, instructor_b, category
    ):
        victim_course = create_course(
            instructor=instructor_a,
            category=category,
            title="Victim Course",
        )
        victim_section = create_section(course=victim_course, title="Victim Section")
        victim_lesson = create_lesson(section=victim_section, title="Victim Lesson")

        attacker_course = create_course(
            instructor=instructor_b,
            category=category,
            title="Attacker Course",
        )

        attacker_client = APIClient()
        attacker_client.force_authenticate(user=instructor_b.user)

        # Direct course access/edit/delete/submit blocked with 403
        assert (
            attacker_client.get(
                reverse("studio-course-detail", kwargs={"pk": victim_course.id})
            ).status_code
            == status.HTTP_403_FORBIDDEN
        )
        assert (
            attacker_client.patch(
                reverse("studio-course-detail", kwargs={"pk": victim_course.id}),
                {"title": "Hacked"},
                format="json",
            ).status_code
            == status.HTTP_403_FORBIDDEN
        )
        assert (
            attacker_client.delete(
                reverse("studio-course-detail", kwargs={"pk": victim_course.id})
            ).status_code
            == status.HTTP_403_FORBIDDEN
        )
        assert (
            attacker_client.post(
                reverse("studio-course-submit", kwargs={"pk": victim_course.id})
            ).status_code
            == status.HTTP_403_FORBIDDEN
        )

        # Nested URL cross-course IDOR (attacker's course_pk + victim's section/lesson) -> 404
        assert (
            attacker_client.patch(
                reverse(
                    "studio-section-detail",
                    kwargs={"course_pk": attacker_course.id, "section_pk": victim_section.id},
                ),
                {"title": "Cross-Course Hijack"},
                format="json",
            ).status_code
            == status.HTTP_404_NOT_FOUND
        )
        assert (
            attacker_client.patch(
                reverse(
                    "studio-lesson-detail",
                    kwargs={"course_pk": attacker_course.id, "lesson_pk": victim_lesson.id},
                ),
                {"title": "Cross-Course Lesson Hijack"},
                format="json",
            ).status_code
            == status.HTTP_404_NOT_FOUND
        )


@pytest.mark.django_db
class TestCourseSubmissionAndAdminModerationAPI:
    def test_submit_reject_resubmit_approve_and_block_published_delete(
        self, instructor_a, admin_user, category
    ):
        course = create_course(
            instructor=instructor_a,
            category=category,
            title="Bilingual UI Craft",
            subtitle="Design systems in Arabic and English.",
            description="Complete guide to building RTL/LTR layouts with logical CSS properties.",
        )
        inst_client = APIClient()
        inst_client.force_authenticate(user=instructor_a.user)

        admin_client = APIClient()
        admin_client.force_authenticate(user=admin_user)

        # Submit fails when curriculum is empty
        early_submit = inst_client.post(
            reverse("studio-course-submit", kwargs={"pk": course.id})
        )
        assert early_submit.status_code == status.HTTP_400_BAD_REQUEST
        assert "readiness" in early_submit.data

        # Add section + lesson, then submit succeeds
        sec = create_section(course=course, title="RTL Foundations")
        create_lesson(section=sec, title="Logical Properties", content="Use ms-* and me-*.")

        submit_res = inst_client.post(reverse("studio-course-submit", kwargs={"pk": course.id}))
        assert submit_res.status_code == status.HTTP_200_OK
        assert submit_res.data["status"] == Course.Status.PENDING_REVIEW

        # Non-admin blocked from admin endpoints
        assert (
            inst_client.get(reverse("studio-admin-courses")).status_code
            == status.HTTP_403_FORBIDDEN
        )
        assert (
            inst_client.post(
                reverse("studio-admin-course-review", kwargs={"pk": course.id}),
                {"decision": "approve"},
                format="json",
            ).status_code
            == status.HTTP_403_FORBIDDEN
        )

        # Admin lists pending_review courses and rejects with feedback
        pending_res = admin_client.get(
            reverse("studio-admin-courses"), {"status": "pending_review"}
        )
        assert pending_res.status_code == status.HTTP_200_OK
        assert len(pending_res.data) == 1

        reject_res = admin_client.post(
            reverse("studio-admin-course-review", kwargs={"pk": course.id}),
            {"decision": "reject", "rejection_reason": "Expand lesson notes."},
            format="json",
        )
        assert reject_res.status_code == status.HTTP_200_OK
        assert reject_res.data["status"] == Course.Status.REJECTED

        # Instructor resubmits and admin approves
        inst_client.post(reverse("studio-course-submit", kwargs={"pk": course.id}))
        approve_res = admin_client.post(
            reverse("studio-admin-course-review", kwargs={"pk": course.id}),
            {"decision": "approve"},
            format="json",
        )
        assert approve_res.status_code == status.HTTP_200_OK
        assert approve_res.data["status"] == Course.Status.PUBLISHED
        assert approve_res.data["published_at"] is not None

        # Published course cannot be hard-deleted by instructor
        del_res = inst_client.delete(reverse("studio-course-detail", kwargs={"pk": course.id}))
        assert del_res.status_code == status.HTTP_400_BAD_REQUEST