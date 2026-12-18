from django.conf import settings
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .authentication import enforce_csrf
from .cookies import clear_auth_cookies, set_auth_cookies
from .serializers import (
    LoginSerializer,
    MessageResponseSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserProfileSerializer,
)
from .services import (
    authenticate_user,
    confirm_password_reset,
    register_user,
    request_password_reset,
    revoke_refresh_token,
    rotate_refresh_token,
)


class CSRFTokenView(APIView):
    """Issue a CSRF cookie for browser clients before state-changing requests."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Auth"],
        summary="Issue CSRF cookie",
        responses={200: MessageResponseSerializer},
    )
    @method_decorator(ensure_csrf_cookie)
    def get(self, request):
        get_token(request)
        return Response({"detail": "CSRF cookie set."}, status=status.HTTP_200_OK)


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "auth_register"

    @extend_schema(
        tags=["Auth"],
        summary="Register a new user account",
        request=RegisterSerializer,
        responses={201: UserProfileSerializer},
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user, access_token, refresh_token = register_user(
            email=data["email"],
            password=data["password"],
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone_number=data.get("phone_number", ""),
            preferred_language=data.get("preferred_language", "ar"),
        )

        response = Response(
            UserProfileSerializer(user, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )
        set_auth_cookies(response, access_token, refresh_token)
        return response


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "auth_login"

    def get_authenticate_header(self, request) -> str:
        return 'Bearer realm="api"'

    @extend_schema(
        tags=["Auth"],
        summary="Log in with email and password",
        request=LoginSerializer,
        responses={200: UserProfileSerializer},
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user, access_token, refresh_token = authenticate_user(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )

        response = Response(
            UserProfileSerializer(user, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )
        set_auth_cookies(response, access_token, refresh_token)
        return response


class TokenRefreshView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "auth_token_refresh"

    def get_authenticate_header(self, request) -> str:
        return 'Bearer realm="api"'
    
    @extend_schema(
        tags=["Auth"],
        summary="Rotate refresh token and issue a fresh access cookie",
        request=None,
        responses={200: MessageResponseSerializer},
    )
    def post(self, request):
        enforce_csrf(request)
        raw_refresh = request.COOKIES.get(settings.AUTH_COOKIE_REFRESH)
        access_token, refresh_token = rotate_refresh_token(raw_refresh)

        response = Response({"detail": "Token refreshed."}, status=status.HTTP_200_OK)
        set_auth_cookies(response, access_token, refresh_token)
        return response


class LogoutView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Auth"],
        summary="Revoke refresh token and clear authentication cookies",
        request=None,
        responses={200: MessageResponseSerializer},
    )
    def post(self, request):
        enforce_csrf(request)
        raw_refresh = request.COOKIES.get(settings.AUTH_COOKIE_REFRESH)
        revoke_refresh_token(raw_refresh)

        response = Response({"detail": "Logged out successfully."}, status=status.HTTP_200_OK)
        clear_auth_cookies(response)
        return response


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "auth_password_reset"

    @extend_schema(
        tags=["Auth"],
        summary="Request a password reset email",
        request=PasswordResetRequestSerializer,
        responses={200: MessageResponseSerializer},
    )
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request_password_reset(email=serializer.validated_data["email"])
        return Response(
            {
                "detail": (
                    "If an account exists for this email, "
                    "password reset instructions have been sent."
                )
            },
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "auth_password_reset"

    @extend_schema(
        tags=["Auth"],
        summary="Confirm password reset using uid and token",
        request=PasswordResetConfirmSerializer,
        responses={200: MessageResponseSerializer},
    )
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        confirm_password_reset(
            uid=data["uid"],
            token=data["token"],
            new_password=data["new_password"],
        )
        return Response(
            {"detail": "Password has been reset successfully."},
            status=status.HTTP_200_OK,
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    @extend_schema(
        tags=["Auth"],
        summary="Retrieve authenticated user profile",
        responses={200: UserProfileSerializer},
    )
    def get(self, request):
        serializer = UserProfileSerializer(request.user, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Auth"],
        summary="Partially update authenticated user profile",
        request=UserProfileSerializer,
        responses={200: UserProfileSerializer},
    )
    def patch(self, request):
        serializer = UserProfileSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)