from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import update_last_login
from django.contrib.auth.tokens import default_token_generator
from django.db import transaction
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from .managers import UserManager
from .tasks import send_password_reset_email

User = get_user_model()


def issue_token_pair(user: User) -> tuple[str, str]:
    """Mint a fresh (access, refresh) JWT string pair for an active user."""
    refresh = RefreshToken.for_user(user)
    return str(refresh.access_token), str(refresh)


@transaction.atomic
def register_user(
    *,
    email: str,
    password: str,
    first_name: str,
    last_name: str,
    phone_number: str = "",
    preferred_language: str = User.Language.ARABIC,
) -> tuple[User, str, str]:
    """Create a new active user account and return (user, access_token, refresh_token)."""
    user = User.objects.create_user(
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        phone_number=phone_number,
        preferred_language=preferred_language,
    )
    update_last_login(None, user)
    access_token, refresh_token = issue_token_pair(user)
    return user, access_token, refresh_token


def authenticate_user(*, email: str, password: str) -> tuple[User, str, str]:
    """Validate credentials, reject inactive accounts, and issue tokens."""
    normalized_email = UserManager.normalize_email(email)
    user = User.objects.filter(email=normalized_email).first()

    if user is None or not user.check_password(password):
        raise AuthenticationFailed("Invalid email or password.")

    if not user.is_active:
        raise AuthenticationFailed("This account is inactive.")

    update_last_login(None, user)
    access_token, refresh_token = issue_token_pair(user)
    return user, access_token, refresh_token


@transaction.atomic
def rotate_refresh_token(raw_refresh_token: str | None) -> tuple[str, str]:
    """
    Validate a refresh token, verify the owner is still active,
    blacklist the consumed token, and issue a rotated pair.
    """
    if not raw_refresh_token:
        raise AuthenticationFailed("Refresh token is missing.")

    try:
        token = RefreshToken(raw_refresh_token)
    except TokenError as exc:
        raise AuthenticationFailed("Refresh token is invalid or expired.") from exc

    user_id = token.get("user_id")
    user = User.objects.filter(id=user_id).first()

    if user is None or not user.is_active:
        try:
            token.blacklist()
        except TokenError:
            pass
        raise AuthenticationFailed("Account is inactive or no longer exists.")

    try:
        token.blacklist()
    except TokenError as exc:
        raise AuthenticationFailed("Refresh token has already been revoked.") from exc

    return issue_token_pair(user)


def revoke_refresh_token(raw_refresh_token: str | None) -> None:
    """Blacklist a refresh token during logout (idempotent if already expired/revoked)."""
    if not raw_refresh_token:
        return
    try:
        token = RefreshToken(raw_refresh_token)
        token.blacklist()
    except TokenError:
        pass


def request_password_reset(*, email: str) -> None:
    """
    Dispatch a password reset email if an active account matches.
    Always returns silently to prevent email enumeration.
    """
    normalized_email = UserManager.normalize_email(email)
    user = User.objects.filter(email=normalized_email, is_active=True).first()
    if user is None:
        return

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    reset_url = (
        f"{settings.FRONTEND_URL}/{user.preferred_language}"
        f"/reset-password?uid={uid}&token={token}"
    )

    send_password_reset_email.delay(
        email=user.email,
        first_name=user.first_name,
        reset_url=reset_url,
        language=user.preferred_language,
    )


@transaction.atomic
def confirm_password_reset(*, uid: str, token: str, new_password: str) -> User:
    """Verify reset token, set new password, and revoke all existing refresh tokens."""
    try:
        user_id = force_str(urlsafe_base64_decode(uid))
        user = User.objects.filter(pk=user_id, is_active=True).first()
    except (TypeError, ValueError, OverflowError):
        user = None

    if user is None or not default_token_generator.check_token(user, token):
        raise ValidationError({"token": ["Password reset link is invalid or has expired."]})

    user.set_password(new_password)
    user.save(update_fields=["password", "updated_at"])

    for outstanding in OutstandingToken.objects.filter(user=user):
        BlacklistedToken.objects.get_or_create(token=outstanding)

    return user