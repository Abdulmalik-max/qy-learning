from django.core.cache import cache
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.cache import (
    PUBLIC_CATALOG_CACHE_TTL,
    PUBLIC_CATEGORIES_CACHE_KEY,
    invalidate_public_catalog_cache,
)
from apps.courses.models import Course
from apps.instructors.models import InstructorProfile

from .models import Category
from .serializers import CategorySerializer, PublicCategorySerializer


def _active_categories_with_counts():
    return (
        Category.objects.filter(is_active=True)
        .annotate(
            published_course_count=Count(
                "courses",
                filter=Q(
                    courses__status=Course.Status.PUBLISHED,
                    courses__instructor__status=InstructorProfile.Status.APPROVED,
                    courses__instructor__user__is_active=True,
                ),
                distinct=True,
            )
        )
        .order_by("display_order", "name_en")
    )


class CategoryListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "public_catalog"

    @extend_schema(
        tags=["Catalog"],
        summary="List active bilingual course categories with published course counts",
        responses={200: PublicCategorySerializer(many=True)},
    )
    def get(self, request):
        cached = cache.get(PUBLIC_CATEGORIES_CACHE_KEY)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        categories = _active_categories_with_counts()
        data = PublicCategorySerializer(categories, many=True).data
        cache.set(PUBLIC_CATEGORIES_CACHE_KEY, data, timeout=PUBLIC_CATALOG_CACHE_TTL)
        return Response(data, status=status.HTTP_200_OK)


class CategoryDetailView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "public_catalog"

    @extend_schema(
        tags=["Catalog"],
        summary="Retrieve an active category by slug",
        responses={200: PublicCategorySerializer},
    )
    def get(self, request, slug):
        category = get_object_or_404(_active_categories_with_counts(), slug=slug)
        return Response(PublicCategorySerializer(category).data, status=status.HTTP_200_OK)


class AdminCategoryListCreateView(APIView):
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=["Catalog Admin"],
        summary="List all categories (active and inactive)",
        responses={200: CategorySerializer(many=True)},
    )
    def get(self, request):
        categories = Category.objects.all()
        return Response(CategorySerializer(categories, many=True).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Catalog Admin"],
        summary="Create a new bilingual category",
        request=CategorySerializer,
        responses={201: CategorySerializer},
    )
    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = serializer.save()
        invalidate_public_catalog_cache()
        return Response(CategorySerializer(category).data, status=status.HTTP_201_CREATED)


class AdminCategoryDetailView(APIView):
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=["Catalog Admin"],
        summary="Retrieve a category by ID",
        responses={200: CategorySerializer},
    )
    def get(self, request, pk):
        category = get_object_or_404(Category, pk=pk)
        return Response(CategorySerializer(category).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Catalog Admin"],
        summary="Update a category",
        request=CategorySerializer,
        responses={200: CategorySerializer},
    )
    def patch(self, request, pk):
        category = get_object_or_404(Category, pk=pk)
        serializer = CategorySerializer(category, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        invalidate_public_catalog_cache()
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Catalog Admin"],
        summary="Delete a category",
        responses={204: None},
    )
    def delete(self, request, pk):
        category = get_object_or_404(Category, pk=pk)
        category.delete()
        invalidate_public_catalog_cache()
        return Response(status=status.HTTP_204_NO_CONTENT)