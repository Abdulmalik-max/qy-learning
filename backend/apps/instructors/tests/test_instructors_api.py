import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.instructors.models import InstructorProfile

User = get_user_model()


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def learner(db):
    return User.objects.create_user(
        email="learner.inst@qylearning.com",
        password="StrongPassword!2026",
        first_name="Sami",
        last_name="Kamel",
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email="admin.inst@qylearning.com",
        password="AdminPassword!2026",
        first_name="Admin",
        last_name="Reviewer",
    )


@pytest.mark.django_db
class TestInstructorOnboardingAPI:
    def test_apply_creates_pending_profile_and_reflects_in_auth_me(self, learner):
        client = APIClient()
        client.force_authenticate(user=learner)

        payload = {
            "headline": "Backend Systems Instructor",
            "bio": "Over eight years designing Django APIs and distributed data systems.",
            "expertise": "Python, Django, PostgreSQL",
            "website_url": "https://example.com",
        }
        res = client.post(reverse("instructor-apply"), payload, format="json")

        assert res.status_code == status.HTTP_201_CREATED
        assert res.data["status"] == InstructorProfile.Status.PENDING
        assert res.data["user_email"] == learner.email

        me_res = client.get(reverse("auth-me"))
        assert me_res.status_code == status.HTTP_200_OK
        assert me_res.data["instructor_status"] == InstructorProfile.Status.PENDING

    def test_duplicate_apply_while_pending_is_rejected(self, learner):
        client = APIClient()
        client.force_authenticate(user=learner)

        payload = {
            "headline": "Backend Instructor",
            "bio": "Teaching clean modular architectures for solo engineers.",
            "expertise": "Django",
        }
        first = client.post(reverse("instructor-apply"), payload, format="json")
        assert first.status_code == status.HTTP_201_CREATED

        second = client.post(reverse("instructor-apply"), payload, format="json")
        assert second.status_code == status.HTTP_400_BAD_REQUEST

    def test_instructor_me_get_404_before_apply_and_patch_blocks_status_tampering(self, learner):
        client = APIClient()
        client.force_authenticate(user=learner)

        not_found = client.get(reverse("instructor-me"))
        assert not_found.status_code == status.HTTP_404_NOT_FOUND

        InstructorProfile.objects.create(
            user=learner,
            headline="Initial Headline",
            bio="Initial bio describing teaching experience in detail.",
            expertise="Python",
        )

        patch_res = client.patch(
            reverse("instructor-me"),
            {
                "headline": "Updated Headline",
                "status": "approved",
                "rejection_reason": "tampered",
            },
            format="json",
        )
        assert patch_res.status_code == status.HTTP_200_OK
        assert patch_res.data["headline"] == "Updated Headline"
        assert patch_res.data["status"] == InstructorProfile.Status.PENDING
        assert patch_res.data["rejection_reason"] == ""


@pytest.mark.django_db
class TestInstructorAdminModerationAPI:
    def test_non_admin_cannot_list_or_review_applications(self, learner):
        profile = InstructorProfile.objects.create(
            user=learner,
            headline="Educator",
            bio="Experienced educator in computer science fundamentals.",
            expertise="CS",
        )
        client = APIClient()
        client.force_authenticate(user=learner)

        list_res = client.get(reverse("instructor-admin-list"))
        assert list_res.status_code == status.HTTP_403_FORBIDDEN

        review_res = client.post(
            reverse("instructor-admin-review", kwargs={"pk": profile.id}),
            {"decision": "approve"},
            format="json",
        )
        assert review_res.status_code == status.HTTP_403_FORBIDDEN

    def test_reject_requires_reason_and_allows_reapplication_then_approval(
        self, learner, admin_user
    ):
        learner_client = APIClient()
        learner_client.force_authenticate(user=learner)

        admin_client = APIClient()
        admin_client.force_authenticate(user=admin_user)

        apply_res = learner_client.post(
            reverse("instructor-apply"),
            {
                "headline": "Design Instructor",
                "bio": "Teaching typography and editorial web design systems.",
                "expertise": "UI/UX",
            },
            format="json",
        )
        profile_id = apply_res.data["id"]

        # Reject without reason must fail
        bad_reject = admin_client.post(
            reverse("instructor-admin-review", kwargs={"pk": profile_id}),
            {"decision": "reject"},
            format="json",
        )
        assert bad_reject.status_code == status.HTTP_400_BAD_REQUEST

        # Reject with reason succeeds
        reject_res = admin_client.post(
            reverse("instructor-admin-review", kwargs={"pk": profile_id}),
            {"decision": "reject", "rejection_reason": "Please expand your portfolio details."},
            format="json",
        )
        assert reject_res.status_code == status.HTTP_200_OK
        assert reject_res.data["status"] == InstructorProfile.Status.REJECTED

        # Learner resubmits after rejection -> returns to pending
        resubmit = learner_client.post(
            reverse("instructor-apply"),
            {
                "headline": "Senior Editorial Designer",
                "bio": "Ten years designing bilingual design systems and educational products.",
                "expertise": "UI/UX, Typography",
                "website_url": "https://portfolio.example.com",
            },
            format="json",
        )
        assert resubmit.status_code == status.HTTP_200_OK
        assert resubmit.data["status"] == InstructorProfile.Status.PENDING
        assert resubmit.data["rejection_reason"] == ""

        # Admin filters pending list and approves
        pending_list = admin_client.get(reverse("instructor-admin-list"), {"status": "pending"})
        assert pending_list.status_code == status.HTTP_200_OK
        assert len(pending_list.data) == 1

        approve_res = admin_client.post(
            reverse("instructor-admin-review", kwargs={"pk": profile_id}),
            {"decision": "approve"},
            format="json",
        )
        assert approve_res.status_code == status.HTTP_200_OK
        assert approve_res.data["status"] == InstructorProfile.Status.APPROVED
        assert approve_res.data["reviewed_at"] is not None