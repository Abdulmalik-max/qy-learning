from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Count, Prefetch, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.courses.models import Course

from .models import InstructorProfile
from .public_serializers import PublicInstructorProfileSerializer
from .serializers import (
    InstructorApplySerializer,
    InstructorProfileSerializer,
    InstructorReviewSerializer,
)
from .services import apply_for_instructor, review_instructor_application


class InstructorApplyView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "instructor_apply"

    @extend_schema(
        tags=["Instructors"],
        summary="Submit or resubmit an instructor application",
        request=InstructorApplySerializer,
        responses={200: InstructorProfileSerializer, 201: InstructorProfileSerializer},
    )
    def post(self, request):
        serializer = InstructorApplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        profile, created = apply_for_instructor(
            user=request.user,
            headline=data["headline"],
            bio=data["bio"],
            expertise=data["expertise"],
            website_url=data.get("website_url", ""),
        )
        http_status = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(InstructorProfileSerializer(profile).data, status=http_status)


class InstructorMeView(APIView):
    permission_classes = [IsAuthenticated]

    def _get_profile(self, user):
        try:
            return user.instructor_profile
        except ObjectDoesNotExist:
            return None

    @extend_schema(
        tags=["Instructors"],
        summary="Retrieve authenticated user's instructor profile",
        responses={200: InstructorProfileSerializer},
    )
    def get(self, request):
        profile = self._get_profile(request.user)
        if profile is None:
            return Response(
                {"detail": "Instructor profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(InstructorProfileSerializer(profile).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Instructors"],
        summary="Update editable instructor profile details",
        request=InstructorProfileSerializer,
        responses={200: InstructorProfileSerializer},
    )
    def patch(self, request):
        profile = self._get_profile(request.user)
        if profile is None:
            return Response(
                {"detail": "Instructor profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = InstructorProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


class AdminInstructorApplicationListView(APIView):
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=["Instructors Admin"],
        summary="List instructor applications (filterable by status)",
        parameters=[
            OpenApiParameter(
                name="status",
                type=str,
                required=False,
                enum=["pending", "approved", "rejected", "suspended"],
            )
        ],
        responses={200: InstructorProfileSerializer(many=True)},
    )
    def get(self, request):
        queryset = InstructorProfile.objects.select_related("user")
        status_filter = request.query_params.get("status")
        if status_filter in InstructorProfile.Status.values:
            queryset = queryset.filter(status=status_filter)

        serializer = InstructorProfileSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AdminInstructorReviewView(APIView):
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=["Instructors Admin"],
        summary="Approve, reject, or suspend an instructor application",
        request=InstructorReviewSerializer,
        responses={200: InstructorProfileSerializer},
    )
    def post(self, request, pk):
        profile = get_object_or_404(InstructorProfile.objects.select_related("user"), pk=pk)
        serializer = InstructorReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        updated = review_instructor_application(
            profile=profile,
            reviewer=request.user,
            decision=serializer.validated_data["decision"],
            rejection_reason=serializer.validated_data.get("rejection_reason", ""),
        )
        return Response(InstructorProfileSerializer(updated).data, status=status.HTTP_200_OK)

class PublicInstructorDetailView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "public_catalog"

    @extend_schema(
        tags=["Instructors"],
        summary="Retrieve an approved instructor's public profile and published courses",
        responses={200: PublicInstructorProfileSerializer},
    )
    def get(self, request, pk):
        published_courses_qs = (
            Course.objects.filter(
                status=Course.Status.PUBLISHED,
                category__is_active=True,
            )
            .select_related("category")
            .annotate(
                lesson_count=Count("sections__lessons", distinct=True),
                total_duration_seconds=Coalesce(Sum("sections__lessons__duration_seconds"), 0),
            )
            .order_by("-published_at", "-created_at")
        )

        profile = get_object_or_404(
            InstructorProfile.objects.select_related("user").prefetch_related(
                Prefetch(
                    "courses",
                    queryset=published_courses_qs,
                    to_attr="prefetched_published_courses",
                )
            ),
            pk=pk,
            status=InstructorProfile.Status.APPROVED,
            user__is_active=True,
        )
        serializer = PublicInstructorProfileSerializer(profile, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)