from django.conf import settings
from rest_framework.authentication import CSRFCheck
from rest_framework.exceptions import PermissionDenied
from rest_framework_simplejwt.authentication import JWTAuthentication


def enforce_csrf(request) -> None:
    """Enforce Django's CSRF check on unsafe HTTP methods for cookie-based requests."""

    def dummy_get_response(req):
        return None

    check = CSRFCheck(dummy_get_response)
    check.process_request(request)
    reason = check.process_view(request, None, (), {})
    if reason:
        raise PermissionDenied(f"CSRF Failed: {reason}")


class CookieJWTAuthentication(JWTAuthentication):
    """
    Authenticates requests using the HttpOnly `qy_access` cookie, falling back
    to the standard `Authorization: Bearer` header when no cookie is present.
    Enforces CSRF whenever cookie authentication is used.
    """

    def authenticate(self, request):
        raw_token = request.COOKIES.get(settings.AUTH_COOKIE_ACCESS)
        if raw_token is not None:
            validated_token = self.get_validated_token(raw_token)
            user = self.get_user(validated_token)
            enforce_csrf(request)
            return user, validated_token

        return super().authenticate(request)