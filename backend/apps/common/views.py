from django.core.cache import cache
from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """Verifies API liveness along with PostgreSQL and Redis connectivity."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["System"],
        summary="Service health check",
        responses={200: dict, 503: dict},
    )
    def get(self, request):
        checks = {"database": "ok", "cache": "ok"}
        healthy = True

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            checks["database"] = "error"
            healthy = False

        try:
            cache.set("health_check_ping", "pong", timeout=5)
            if cache.get("health_check_ping") != "pong":
                raise RuntimeError("Cache read mismatch")
        except Exception:
            checks["cache"] = "error"
            healthy = False

        http_status = status.HTTP_200_OK if healthy else status.HTTP_503_SERVICE_UNAVAILABLE
        return Response(
            {"status": "healthy" if healthy else "degraded", "checks": checks},
            status=http_status,
        )