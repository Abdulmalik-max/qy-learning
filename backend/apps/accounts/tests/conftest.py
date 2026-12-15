import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture(autouse=True)
def clear_cache_between_tests():
    """Reset LocMemCache before and after each test to isolate throttle counters."""
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def csrf_client() -> APIClient:
    """APIClient with Django CSRF enforcement enabled to mirror browser requests."""
    return APIClient(enforce_csrf_checks=True)


@pytest.fixture
def user_factory(db):
    def create_user(**overrides):
        defaults = {
            "email": "learner@qylearning.com",
            "password": "StrongPassword!2026",
            "first_name": "Tariq",
            "last_name": "Mansour",
            "preferred_language": User.Language.ARABIC,
            "is_active": True,
        }
        defaults.update(overrides)
        return User.objects.create_user(**defaults)

    return create_user


def get_csrf_headers(client: APIClient) -> dict[str, str]:
    """Fetch /api/v1/auth/csrf/ and return the X-CSRFToken header dict."""
    response = client.get(reverse("auth-csrf"))
    assert response.status_code == 200
    csrf_token = response.cookies["csrftoken"].value
    return {"HTTP_X_CSRFTOKEN": csrf_token}