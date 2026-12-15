from django.conf import settings
from rest_framework.response import Response

REFRESH_COOKIE_PATH = "/api/v1/auth/"


def set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    """
    Attach HttpOnly access and refresh JWT cookies to an HTTP response.
    The access cookie is valid for the duration of the access token lifetime.
    The refresh cookie is valid for the duration of the refresh token lifetime.
    """
    access_max_age = int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds())
    refresh_max_age = int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds())

    common_kwargs = {
        "httponly": True,
        "secure": settings.AUTH_COOKIE_SECURE,
        "samesite": settings.AUTH_COOKIE_SAMESITE,
        "domain": settings.AUTH_COOKIE_DOMAIN,
    }

    response.set_cookie(
        key=settings.AUTH_COOKIE_ACCESS,
        value=access_token,
        max_age=access_max_age,
        path="/",
        **common_kwargs,
    )
    response.set_cookie(
        key=settings.AUTH_COOKIE_REFRESH,
        value=refresh_token,
        max_age=refresh_max_age,
        path=REFRESH_COOKIE_PATH,
        **common_kwargs,
    )


def clear_auth_cookies(response: Response) -> None:
    """Expire both HttpOnly authentication cookies."""
    response.delete_cookie(
        key=settings.AUTH_COOKIE_ACCESS,
        path="/",
        domain=settings.AUTH_COOKIE_DOMAIN,
        samesite=settings.AUTH_COOKIE_SAMESITE,
    )
    response.delete_cookie(
        key=settings.AUTH_COOKIE_REFRESH,
        path=REFRESH_COOKIE_PATH,
        domain=settings.AUTH_COOKIE_DOMAIN,
        samesite=settings.AUTH_COOKIE_SAMESITE,
    )