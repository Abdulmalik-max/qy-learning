from django.core.cache import cache
from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.cache import (
    PUBLIC_CATALOG_CACHE_TTL,
    PUBLIC_FEATURED_COURSES_CACHE_KEY,
)

from .models import Course
from .public_serializers import (
    PublicCourseDetailSerializer,
    PublicCourseListSerializer,
)
from .queries import public_course_detail_queryset, public_course_list_queryset

ORDERING_MAP = {
    "newest": ("-published_at", "-created_at"),
    "price_asc": ("price", "-published_at"),
    "price_desc": ("-price", "-published_at"),
}


class PublicCoursePagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 48


class PublicCourseListView(generics.ListAPIView):
    """Paginated, searchable, and filterable catalog of published courses."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "public_catalog"
    serializer_class = PublicCourseListSerializer
    pagination_class = PublicCoursePagination

    def get_queryset(self):
        queryset = public_course_list_queryset()
        params = self.request.query_params

        q = (params.get("q") or "").strip()
        if q:
            queryset = queryset.filter(
                Q(title__icontains=q)
                | Q(subtitle__icontains=q)
                | Q(description__icontains=q)
                | Q(instructor__user__first_name__icontains=q)
                | Q(instructor__user__last_name__icontains=q)
            )

        category_slug = (params.get("category") or "").strip()
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        language = (params.get("language") or "").strip()
        if language in Course.Language.values:
            queryset = queryset.filter(language=language)

        level = (params.get("level") or "").strip()
        if level in Course.Level.values:
            queryset = queryset.filter(level=level)

        is_free_raw = (params.get("is_free") or "").strip().lower()
        if is_free_raw in {"true", "1"}:
            queryset = queryset.filter(is_free=True)
        elif is_free_raw in {"false", "0"}:
            queryset = queryset.filter(is_free=False)

        ordering_key = (params.get("ordering") or "newest").strip()
        order_fields = ORDERING_MAP.get(ordering_key, ORDERING_MAP["newest"])
        return queryset.order_by(*order_fields)

    @extend_schema(
        tags=["Public Courses"],
        summary="Discover published courses with search, filters, sorting, and pagination",
        parameters=[
            OpenApiParameter(name="q", type=str, required=False),
            OpenApiParameter(name="category", type=str, required=False),
            OpenApiParameter(
                name="language",
                type=str,
                required=False,
                enum=["ar", "en"],
            ),
            OpenApiParameter(
                name="level",
                type=str,
                required=False,
                enum=["beginner", "intermediate", "advanced", "all_levels"],
            ),
            OpenApiParameter(name="is_free", type=bool, required=False),
            OpenApiParameter(
                name="ordering",
                type=str,
                required=False,
                enum=["newest", "price_asc", "price_desc"],
            ),
            OpenApiParameter(name="page", type=int, required=False),
            OpenApiParameter(name="page_size", type=int, required=False),
        ],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PublicFeaturedCoursesView(APIView):
    """Latest 6 published courses cached in Redis for the editorial homepage."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "public_catalog"

    @extend_schema(
        tags=["Public Courses"],
        summary="Retrieve featured published courses for the homepage",
        responses={200: PublicCourseListSerializer(many=True)},
    )
    def get(self, request):
        cached = cache.get(PUBLIC_FEATURED_COURSES_CACHE_KEY)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        courses = public_course_list_queryset().order_by("-published_at", "-created_at")[:6]
        data = PublicCourseListSerializer(courses, many=True).data
        cache.set(PUBLIC_FEATURED_COURSES_CACHE_KEY, data, timeout=PUBLIC_CATALOG_CACHE_TTL)
        return Response(data, status=status.HTTP_200_OK)


class PublicCourseDetailView(APIView):
    """Retrieve a single published course with preview-redacted syllabus."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "public_catalog"

    @extend_schema(
        tags=["Public Courses"],
        summary="Retrieve public course detail and syllabus by slug",
        responses={200: PublicCourseDetailSerializer},
    )
    def get(self, request, slug):
        course = get_object_or_404(public_course_detail_queryset(), slug=slug)
        serializer = PublicCourseDetailSerializer(course, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)