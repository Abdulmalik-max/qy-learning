import uuid

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

User = get_user_model()


@pytest.mark.django_db
class TestCustomUserModel:
    def test_create_user_with_uuid_and_normalized_email(self):
        user = User.objects.create_user(
            email="  Learner.One@Example.COM  ",
            password="StrongPassword!2026",
            first_name="Ali",
            last_name="Hassan",
        )

        assert isinstance(user.id, uuid.UUID)
        assert user.email == "learner.one@example.com"
        assert user.full_name == "Ali Hassan"
        assert user.is_active is True
        assert user.is_staff is False
        assert user.is_superuser is False
        assert user.preferred_language == User.Language.ARABIC
        assert user.phone_number == ""
        assert user.password != "StrongPassword!2026"
        assert user.check_password("StrongPassword!2026") is True

    def test_duplicate_email_case_insensitive_rejected(self):
        User.objects.create_user(
            email="student@qylearning.com",
            password="StrongPassword!2026",
            first_name="Sara",
            last_name="Nasser",
        )

        with pytest.raises(IntegrityError):
            with transaction.atomic():
                User.objects.create_user(
                    email="STUDENT@QYLEARNING.COM",
                    password="AnotherPassword!2026",
                    first_name="Sara",
                    last_name="Duplicate",
                )

    def test_create_superuser_sets_admin_flags(self):
        admin_user = User.objects.create_superuser(
            email="Admin@Qylearning.com",
            password="AdminPassword!2026",
            first_name="Platform",
            last_name="Admin",
        )

        assert admin_user.email == "admin@qylearning.com"
        assert admin_user.is_staff is True
        assert admin_user.is_superuser is True
        assert admin_user.is_active is True

    def test_create_superuser_requires_staff_and_superuser_flags(self):
        with pytest.raises(ValueError, match="is_staff=True"):
            User.objects.create_superuser(
                email="badadmin@qylearning.com",
                password="AdminPassword!2026",
                first_name="Bad",
                last_name="Admin",
                is_staff=False,
            )

        with pytest.raises(ValueError, match="is_superuser=True"):
            User.objects.create_superuser(
                email="badadmin2@qylearning.com",
                password="AdminPassword!2026",
                first_name="Bad",
                last_name="Admin",
                is_superuser=False,
            )

    def test_missing_required_fields_raise_value_error(self):
        with pytest.raises(ValueError, match="email"):
            User.objects.create_user(
                email="",
                password="StrongPassword!2026",
                first_name="Ali",
                last_name="Hassan",
            )

        with pytest.raises(ValueError, match="First name"):
            User.objects.create_user(
                email="nofirst@qylearning.com",
                password="StrongPassword!2026",
                first_name="",
                last_name="Hassan",
            )

        with pytest.raises(ValueError, match="Last name"):
            User.objects.create_user(
                email="nolast@qylearning.com",
                password="StrongPassword!2026",
                first_name="Ali",
                last_name="",
            )

    def test_phone_number_validation(self):
        user = User.objects.create_user(
            email="phone@qylearning.com",
            password="StrongPassword!2026",
            first_name="Omar",
            last_name="Saleh",
            phone_number="+967 777 123 456",
        )
        user.full_clean()

        user.phone_number = "invalid-abc!"
        with pytest.raises(ValidationError):
            user.full_clean()