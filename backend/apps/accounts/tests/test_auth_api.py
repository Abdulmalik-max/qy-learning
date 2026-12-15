import re

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.urls import reverse
from rest_framework import status

from .conftest import get_csrf_headers

User = get_user_model()


@pytest.mark.django_db
class TestRegistrationAPI:
    def test_register_normalizes_email_hashes_password_and_sets_cookies(self, api_client):
        payload = {
            "email": "  New.Student@Example.COM ",
            "first_name": "Lina",
            "last_name": "Al-Harbi",
            "phone_number": "+967 770 111 222",
            "preferred_language": "en",
            "password": "AtelierPassword!2026",
            "password_confirm": "AtelierPassword!2026",
        }

        response = api_client.post(reverse("auth-register"), payload, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["email"] == "new.student@example.com"
        assert response.data["full_name"] == "Lina Al-Harbi"
        assert response.data["preferred_language"] == "en"
        assert settings.AUTH_COOKIE_ACCESS in response.cookies
        assert settings.AUTH_COOKIE_REFRESH in response.cookies
        assert response.cookies[settings.AUTH_COOKIE_ACCESS]["httponly"] is True
        assert response.cookies[settings.AUTH_COOKIE_REFRESH]["httponly"] is True

        user = User.objects.get(email="new.student@example.com")
        assert user.password != "AtelierPassword!2026"
        assert user.check_password("AtelierPassword!2026") is True

    def test_register_rejects_duplicate_email_case_insensitive(self, api_client, user_factory):
        user_factory(email="existing@qylearning.com")
        payload = {
            "email": "EXISTING@QYLEARNING.COM",
            "first_name": "Copy",
            "last_name": "Account",
            "password": "AtelierPassword!2026",
            "password_confirm": "AtelierPassword!2026",
        }

        response = api_client.post(reverse("auth-register"), payload, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "email" in response.data

    def test_register_rejects_password_mismatch_and_weak_password(self, api_client):
        mismatch_payload = {
            "email": "mismatch@qylearning.com",
            "first_name": "Nadia",
            "last_name": "Karim",
            "password": "AtelierPassword!2026",
            "password_confirm": "DifferentPassword!2026",
        }
        mismatch_res = api_client.post(reverse("auth-register"), mismatch_payload, format="json")
        assert mismatch_res.status_code == status.HTTP_400_BAD_REQUEST
        assert "password_confirm" in mismatch_res.data

        weak_payload = {
            "email": "weak@qylearning.com",
            "first_name": "Nadia",
            "last_name": "Karim",
            "password": "password123",
            "password_confirm": "password123",
        }
        weak_res = api_client.post(reverse("auth-register"), weak_payload, format="json")
        assert weak_res.status_code == status.HTTP_400_BAD_REQUEST
        assert "password" in weak_res.data


@pytest.mark.django_db
class TestLoginAPI:
    def test_login_succeeds_with_case_insensitive_email_and_sets_cookies(
        self, api_client, user_factory
    ):
        user_factory(email="student@qylearning.com", password="StrongPassword!2026")

        response = api_client.post(
            reverse("auth-login"),
            {"email": "STUDENT@QYLEARNING.COM", "password": "StrongPassword!2026"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["email"] == "student@qylearning.com"
        assert settings.AUTH_COOKIE_ACCESS in response.cookies
        assert settings.AUTH_COOKIE_REFRESH in response.cookies

    def test_login_rejects_invalid_credentials(self, api_client, user_factory):
        user_factory(email="student@qylearning.com", password="StrongPassword!2026")

        wrong_pw = api_client.post(
            reverse("auth-login"),
            {"email": "student@qylearning.com", "password": "WrongPassword!999"},
            format="json",
        )
        assert wrong_pw.status_code == status.HTTP_401_UNAUTHORIZED

        unknown_email = api_client.post(
            reverse("auth-login"),
            {"email": "nobody@qylearning.com", "password": "StrongPassword!2026"},
            format="json",
        )
        assert unknown_email.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_rejects_inactive_user(self, api_client, user_factory):
        user_factory(
            email="inactive@qylearning.com",
            password="StrongPassword!2026",
            is_active=False,
        )

        response = api_client.post(
            reverse("auth-login"),
            {"email": "inactive@qylearning.com", "password": "StrongPassword!2026"},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert settings.AUTH_COOKIE_ACCESS not in response.cookies


@pytest.mark.django_db
class TestTokenRefreshAndLogoutAPI:
    def test_token_refresh_rotates_and_blacklists_previous_token(self, api_client, user_factory):
        user_factory(email="rotate@qylearning.com", password="StrongPassword!2026")
        login_res = api_client.post(
            reverse("auth-login"),
            {"email": "rotate@qylearning.com", "password": "StrongPassword!2026"},
            format="json",
        )
        old_refresh = login_res.cookies[settings.AUTH_COOKIE_REFRESH].value

        refresh_res = api_client.post(reverse("auth-token-refresh"))
        assert refresh_res.status_code == status.HTTP_200_OK
        new_refresh = refresh_res.cookies[settings.AUTH_COOKIE_REFRESH].value
        assert new_refresh != old_refresh

        # Replaying the rotated (now blacklisted) refresh token must fail
        api_client.cookies[settings.AUTH_COOKIE_REFRESH] = old_refresh
        replay_res = api_client.post(reverse("auth-token-refresh"))
        assert replay_res.status_code == status.HTTP_401_UNAUTHORIZED

    def test_token_refresh_rejects_deactivated_user(self, api_client, user_factory):
        user = user_factory(email="deactivate@qylearning.com", password="StrongPassword!2026")
        api_client.post(
            reverse("auth-login"),
            {"email": "deactivate@qylearning.com", "password": "StrongPassword!2026"},
            format="json",
        )

        user.is_active = False
        user.save(update_fields=["is_active"])

        refresh_res = api_client.post(reverse("auth-token-refresh"))
        assert refresh_res.status_code == status.HTTP_401_UNAUTHORIZED

    def test_logout_revokes_refresh_token_and_clears_cookies(self, api_client, user_factory):
        user_factory(email="logout@qylearning.com", password="StrongPassword!2026")
        login_res = api_client.post(
            reverse("auth-login"),
            {"email": "logout@qylearning.com", "password": "StrongPassword!2026"},
            format="json",
        )
        refresh_before_logout = login_res.cookies[settings.AUTH_COOKIE_REFRESH].value

        logout_res = api_client.post(reverse("auth-logout"))
        assert logout_res.status_code == status.HTTP_200_OK
        assert logout_res.cookies[settings.AUTH_COOKIE_ACCESS].value == ""
        assert logout_res.cookies[settings.AUTH_COOKIE_REFRESH].value == ""

        # Attempting to refresh with the revoked token must fail
        api_client.cookies[settings.AUTH_COOKIE_REFRESH] = refresh_before_logout
        refresh_res = api_client.post(reverse("auth-token-refresh"))
        assert refresh_res.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestPasswordResetAPI:
    def test_password_reset_full_flow_and_token_revocation(self, api_client, user_factory):
        user_factory(
            email="reset@qylearning.com",
            password="OldPassword!2026",
            preferred_language="en",
        )
        login_res = api_client.post(
            reverse("auth-login"),
            {"email": "reset@qylearning.com", "password": "OldPassword!2026"},
            format="json",
        )
        old_refresh = login_res.cookies[settings.AUTH_COOKIE_REFRESH].value

        request_res = api_client.post(
            reverse("auth-password-reset"),
            {"email": "reset@qylearning.com"},
            format="json",
        )
        assert request_res.status_code == status.HTTP_200_OK
        assert len(mail.outbox) == 1

        body = mail.outbox[0].body
        match = re.search(r"uid=([^&\s]+)&token=([^\s]+)", body)
        assert match is not None
        uid, token = match.group(1), match.group(2)

        confirm_res = api_client.post(
            reverse("auth-password-reset-confirm"),
            {
                "uid": uid,
                "token": token,
                "new_password": "NewAtelierPassword!2026",
                "new_password_confirm": "NewAtelierPassword!2026",
            },
            format="json",
        )
        assert confirm_res.status_code == status.HTTP_200_OK

        # Old refresh token issued before password reset must be revoked
        api_client.cookies[settings.AUTH_COOKIE_REFRESH] = old_refresh
        refresh_res = api_client.post(reverse("auth-token-refresh"))
        assert refresh_res.status_code == status.HTTP_401_UNAUTHORIZED

        # Reusing the same reset token must fail
        reuse_res = api_client.post(
            reverse("auth-password-reset-confirm"),
            {
                "uid": uid,
                "token": token,
                "new_password": "AnotherPassword!2026",
                "new_password_confirm": "AnotherPassword!2026",
            },
            format="json",
        )
        assert reuse_res.status_code == status.HTTP_400_BAD_REQUEST

        # Login succeeds with the new password
        new_login = api_client.post(
            reverse("auth-login"),
            {"email": "reset@qylearning.com", "password": "NewAtelierPassword!2026"},
            format="json",
        )
        assert new_login.status_code == status.HTTP_200_OK

    def test_password_reset_unknown_email_returns_generic_200(self, api_client):
        response = api_client.post(
            reverse("auth-password-reset"),
            {"email": "ghost@qylearning.com"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        assert len(mail.outbox) == 0


@pytest.mark.django_db
class TestProfileAndPermissionsAPI:
    def test_me_requires_authentication(self, api_client):
        response = api_client.get(reverse("auth-me"))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_me_get_and_patch_updates_editable_fields_only(self, api_client, user_factory):
        user_factory(email="profile@qylearning.com", password="StrongPassword!2026")
        api_client.post(
            reverse("auth-login"),
            {"email": "profile@qylearning.com", "password": "StrongPassword!2026"},
            format="json",
        )

        get_res = api_client.get(reverse("auth-me"))
        assert get_res.status_code == status.HTTP_200_OK
        assert get_res.data["email"] == "profile@qylearning.com"

        patch_res = api_client.patch(
            reverse("auth-me"),
            {
                "first_name": "Amina",
                "last_name": "Saeed",
                "phone_number": "+967 771 555 888",
                "preferred_language": "en",
                "email": "hacked@qylearning.com",
                "is_staff": True,
            },
            format="json",
        )
        assert patch_res.status_code == status.HTTP_200_OK
        assert patch_res.data["first_name"] == "Amina"
        assert patch_res.data["last_name"] == "Saeed"
        assert patch_res.data["preferred_language"] == "en"
        # Read-only fields must remain unchanged
        assert patch_res.data["email"] == "profile@qylearning.com"
        assert patch_res.data["is_staff"] is False


@pytest.mark.django_db
class TestCSRFAndRateLimiting:
    def test_csrf_enforced_on_cookie_authenticated_unsafe_requests(
        self, csrf_client, user_factory
    ):
        user_factory(email="csrf@qylearning.com", password="StrongPassword!2026")
        headers = get_csrf_headers(csrf_client)

        login_res = csrf_client.post(
            reverse("auth-login"),
            {"email": "csrf@qylearning.com", "password": "StrongPassword!2026"},
            format="json",
            **headers,
        )
        assert login_res.status_code == status.HTTP_200_OK

        # Unsafe PATCH without X-CSRFToken header must be rejected with 403
        no_csrf_patch = csrf_client.patch(
            reverse("auth-me"),
            {"first_name": "Blocked"},
            format="json",
        )
        assert no_csrf_patch.status_code == status.HTTP_403_FORBIDDEN

        # Unsafe PATCH with valid X-CSRFToken header succeeds
        with_csrf_patch = csrf_client.patch(
            reverse("auth-me"),
            {"first_name": "Allowed"},
            format="json",
            **headers,
        )
        assert with_csrf_patch.status_code == status.HTTP_200_OK
        assert with_csrf_patch.data["first_name"] == "Allowed"

        # Logout without X-CSRFToken header must be rejected with 403
        no_csrf_logout = csrf_client.post(reverse("auth-logout"))
        assert no_csrf_logout.status_code == status.HTTP_403_FORBIDDEN

        # Logout with X-CSRFToken header succeeds
        with_csrf_logout = csrf_client.post(reverse("auth-logout"), **headers)
        assert with_csrf_logout.status_code == status.HTTP_200_OK

    def test_login_rate_limiting_blocks_after_threshold(self, api_client):
        url = reverse("auth-login")
        payload = {"email": "brute@qylearning.com", "password": "WrongPassword!2026"}

        for _ in range(10):
            res = api_client.post(url, payload, format="json")
            assert res.status_code == status.HTTP_401_UNAUTHORIZED

        throttled = api_client.post(url, payload, format="json")
        assert throttled.status_code == status.HTTP_429_TOO_MANY_REQUESTS