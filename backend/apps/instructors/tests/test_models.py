import uuid

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from apps.instructors.models import InstructorProfile

User = get_user_model()


@pytest.mark.django_db
class TestInstructorProfileModel:
    def test_create_instructor_profile_defaults_to_pending(self):
        user = User.objects.create_user(
            email="teacher@qylearning.com",
            password="StrongPassword!2026",
            first_name="Khaled",
            last_name="Noman",
        )
        profile = InstructorProfile.objects.create(
            user=user,
            headline="Senior Django & Backend Architect",
            bio="10 years building scalable Python web applications.",
            expertise="Python, Django, PostgreSQL",
        )

        assert isinstance(profile.id, uuid.UUID)
        assert profile.status == InstructorProfile.Status.PENDING
        assert profile.is_approved is False
        assert profile.reviewed_by is None
        assert profile.reviewed_at is None
        assert str(profile) == "teacher@qylearning.com (pending)"

    def test_user_can_have_only_one_instructor_profile(self):
        user = User.objects.create_user(
            email="unique.inst@qylearning.com",
            password="StrongPassword!2026",
            first_name="Mona",
            last_name="Adel",
        )
        InstructorProfile.objects.create(
            user=user,
            headline="UI/UX Designer",
            bio="Editorial interface designer.",
            expertise="Design Systems",
        )

        with pytest.raises(IntegrityError):
            with transaction.atomic():
                InstructorProfile.objects.create(
                    user=user,
                    headline="Duplicate Profile",
                    bio="Should fail.",
                    expertise="Design",
                )

    def test_user_cannot_be_deleted_while_instructor_profile_exists(self):
        user = User.objects.create_user(
            email="protected@qylearning.com",
            password="StrongPassword!2026",
            first_name="Yousef",
            last_name="Ali",
        )
        InstructorProfile.objects.create(
            user=user,
            headline="Math Educator",
            bio="Calculus and linear algebra instructor.",
            expertise="Mathematics",
        )

        with pytest.raises(ProtectedError):
            user.delete()