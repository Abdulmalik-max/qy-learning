from django.db.models import Count, Prefetch
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.instructors.permissions import IsApprovedInstructor

from .models import Course, Lesson, Section
from .permissions import IsCourseOwner
from .serializers import (
    CourseCreateSerializer,
    CourseDetailSerializer,
    CourseListSerializer,
    CourseReviewSerializer,
    CourseUpdateSerializer,
    LessonSerializer,
    LessonWriteSerializer,
    ReorderSerializer,
    SectionSerializer,
    SectionWriteSerializer,
)
from .services import (
    create_course,
    create_lesson,
    create_section,
    delete_course,
    delete_lesson,
    delete_section,
    reorder_lessons,
    reorder_sections,
    review_course,
    submit_course_for_review,
    update_course,
)


def _course_detail_queryset():
    return (
        Course.objects.select_related("instructor__user", "category")
        .prefetch_related(
            Prefetch(
                "sections",
                queryset=Section.objects.order_by("order").prefetch_related(
                    Prefetch("lessons", queryset=Lesson.objects.order_by("order"))
                ),
            )
        )
    )


def _course_list_queryset():
    return (
        Course.objects.select_related("instructor__user", "category")
        .annotate(
            annotated_section_count=Count("sections", distinct=True),
            annotated_lesson_count=Count("sections__lessons", distinct=True),
        )
    )


class StudioCourseListCreateView(APIView):
    permission_classes = [IsApprovedInstructor]

    def get_throttles(self):
        if self.request.method == "POST":
            self.throttle_scope = "studio_course_create"
        else:
            self.throttle_scope = None
        return super().get_throttles()

    @extend_schema(
        tags=["Studio Courses"],
        summary="List courses authored by the authenticated instructor",
        responses={200: CourseListSerializer(many=True)},
    )
    def get(self, request):
        courses = _course_list_queryset().filter(instructor=request.user.instructor_profile)
        serializer = CourseListSerializer(courses, many=True, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Studio Courses"],
        summary="Create a new draft course",
        request=CourseCreateSerializer,
        responses={201: CourseDetailSerializer},
    )
    def post(self, request):
        serializer = CourseCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        course = create_course(
            instructor=request.user.instructor_profile,
            **serializer.validated_data,
        )
        detailed = _course_detail_queryset().get(pk=course.pk)
        return Response(
            CourseDetailSerializer(detailed, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class StudioCourseDetailView(APIView):
    permission_classes = [IsApprovedInstructor, IsCourseOwner]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def _get_owned_course(self, request, pk) -> Course:
        course = get_object_or_404(_course_detail_queryset(), pk=pk)
        self.check_object_permissions(request, course)
        return course

    @extend_schema(
        tags=["Studio Courses"],
        summary="Retrieve full course details, curriculum, and readiness checklist",
        responses={200: CourseDetailSerializer},
    )
    def get(self, request, pk):
        course = self._get_owned_course(request, pk)
        return Response(
            CourseDetailSerializer(course, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["Studio Courses"],
        summary="Partially update an owned course",
        request=CourseUpdateSerializer,
        responses={200: CourseDetailSerializer},
    )
    def patch(self, request, pk):
        course = self._get_owned_course(request, pk)
        serializer = CourseUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        updated = update_course(course, **serializer.validated_data)
        detailed = _course_detail_queryset().get(pk=updated.pk)
        return Response(
            CourseDetailSerializer(detailed, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["Studio Courses"],
        summary="Delete a draft or rejected course",
        responses={204: None},
    )
    def delete(self, request, pk):
        course = self._get_owned_course(request, pk)
        delete_course(course)
        return Response(status=status.HTTP_204_NO_CONTENT)


class StudioCourseSubmitView(APIView):
    permission_classes = [IsApprovedInstructor, IsCourseOwner]

    @extend_schema(
        tags=["Studio Courses"],
        summary="Validate readiness and submit a course for administrator review",
        request=None,
        responses={200: CourseDetailSerializer},
    )
    def post(self, request, pk):
        course = get_object_or_404(_course_detail_queryset(), pk=pk)
        self.check_object_permissions(request, course)

        submitted = submit_course_for_review(course)
        detailed = _course_detail_queryset().get(pk=submitted.pk)
        return Response(
            CourseDetailSerializer(detailed, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )


class StudioSectionCreateView(APIView):
    permission_classes = [IsApprovedInstructor, IsCourseOwner]

    @extend_schema(
        tags=["Studio Curriculum"],
        summary="Add a new section to an owned course",
        request=SectionWriteSerializer,
        responses={201: SectionSerializer},
    )
    def post(self, request, course_pk):
        course = get_object_or_404(Course.objects.select_related("instructor"), pk=course_pk)
        self.check_object_permissions(request, course)

        serializer = SectionWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        section = create_section(course=course, **serializer.validated_data)
        return Response(SectionSerializer(section).data, status=status.HTTP_201_CREATED)


class StudioSectionDetailView(APIView):
    permission_classes = [IsApprovedInstructor, IsCourseOwner]

    def _get_owned_section(self, request, course_pk, section_pk) -> Section:
        course = get_object_or_404(Course.objects.select_related("instructor"), pk=course_pk)
        self.check_object_permissions(request, course)
        return get_object_or_404(
            Section.objects.prefetch_related("lessons"),
            pk=section_pk,
            course=course,
        )

    @extend_schema(
        tags=["Studio Curriculum"],
        summary="Update a section title or description",
        request=SectionWriteSerializer,
        responses={200: SectionSerializer},
    )
    def patch(self, request, course_pk, section_pk):
        section = self._get_owned_section(request, course_pk, section_pk)
        serializer = SectionWriteSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        update_fields = ["updated_at"]
        for field, value in serializer.validated_data.items():
            setattr(section, field, value.strip() if isinstance(value, str) else value)
            update_fields.append(field)
        section.save(update_fields=update_fields)

        return Response(SectionSerializer(section).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Studio Curriculum"],
        summary="Delete a section and compact remaining section orders",
        responses={204: None},
    )
    def delete(self, request, course_pk, section_pk):
        section = self._get_owned_section(request, course_pk, section_pk)
        delete_section(section)
        return Response(status=status.HTTP_204_NO_CONTENT)


class StudioSectionReorderView(APIView):
    permission_classes = [IsApprovedInstructor, IsCourseOwner]

    @extend_schema(
        tags=["Studio Curriculum"],
        summary="Atomically reorder sections within an owned course",
        request=ReorderSerializer,
        responses={200: SectionSerializer(many=True)},
    )
    def post(self, request, course_pk):
        course = get_object_or_404(Course.objects.select_related("instructor"), pk=course_pk)
        self.check_object_permissions(request, course)

        serializer = ReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reordered = reorder_sections(course, serializer.validated_data["ordered_ids"])
        return Response(SectionSerializer(reordered, many=True).data, status=status.HTTP_200_OK)


class StudioLessonCreateView(APIView):
    permission_classes = [IsApprovedInstructor, IsCourseOwner]

    @extend_schema(
        tags=["Studio Curriculum"],
        summary="Add a new lesson to a section in an owned course",
        request=LessonWriteSerializer,
        responses={201: LessonSerializer},
    )
    def post(self, request, course_pk, section_pk):
        course = get_object_or_404(Course.objects.select_related("instructor"), pk=course_pk)
        self.check_object_permissions(request, course)
        section = get_object_or_404(Section, pk=section_pk, course=course)

        serializer = LessonWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        lesson = create_lesson(section=section, **serializer.validated_data)
        return Response(LessonSerializer(lesson).data, status=status.HTTP_201_CREATED)


class StudioLessonDetailView(APIView):
    permission_classes = [IsApprovedInstructor, IsCourseOwner]

    def _get_owned_lesson(self, request, course_pk, lesson_pk) -> Lesson:
        course = get_object_or_404(Course.objects.select_related("instructor"), pk=course_pk)
        self.check_object_permissions(request, course)
        return get_object_or_404(Lesson, pk=lesson_pk, section__course=course)

    @extend_schema(
        tags=["Studio Curriculum"],
        summary="Update a lesson inside an owned course",
        request=LessonWriteSerializer,
        responses={200: LessonSerializer},
    )
    def patch(self, request, course_pk, lesson_pk):
        lesson = self._get_owned_lesson(request, course_pk, lesson_pk)
        serializer = LessonWriteSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        update_fields = ["updated_at"]
        for field, value in serializer.validated_data.items():
            if field == "title" and isinstance(value, str):
                value = value.strip()
            setattr(lesson, field, value)
            update_fields.append(field)
        lesson.save(update_fields=update_fields)

        return Response(LessonSerializer(lesson).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Studio Curriculum"],
        summary="Delete a lesson and compact remaining lesson orders",
        responses={204: None},
    )
    def delete(self, request, course_pk, lesson_pk):
        lesson = self._get_owned_lesson(request, course_pk, lesson_pk)
        delete_lesson(lesson)
        return Response(status=status.HTTP_204_NO_CONTENT)


class StudioLessonReorderView(APIView):
    permission_classes = [IsApprovedInstructor, IsCourseOwner]

    @extend_schema(
        tags=["Studio Curriculum"],
        summary="Atomically reorder lessons within a section",
        request=ReorderSerializer,
        responses={200: LessonSerializer(many=True)},
    )
    def post(self, request, course_pk, section_pk):
        course = get_object_or_404(Course.objects.select_related("instructor"), pk=course_pk)
        self.check_object_permissions(request, course)
        section = get_object_or_404(Section, pk=section_pk, course=course)

        serializer = ReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reordered = reorder_lessons(section, serializer.validated_data["ordered_ids"])
        return Response(LessonSerializer(reordered, many=True).data, status=status.HTTP_200_OK)


class AdminCourseListView(APIView):
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=["Studio Admin"],
        summary="List courses for administrator moderation",
        parameters=[
            OpenApiParameter(
                name="status",
                type=str,
                required=False,
                enum=["draft", "pending_review", "published", "rejected", "archived"],
            )
        ],
        responses={200: CourseListSerializer(many=True)},
    )
    def get(self, request):
        queryset = _course_list_queryset()
        status_filter = request.query_params.get("status")
        if status_filter in Course.Status.values:
            queryset = queryset.filter(status=status_filter)

        serializer = CourseListSerializer(queryset, many=True, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class AdminCourseReviewView(APIView):
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=["Studio Admin"],
        summary="Approve, reject, or archive a course",
        request=CourseReviewSerializer,
        responses={200: CourseDetailSerializer},
    )
    def post(self, request, pk):
        course = get_object_or_404(_course_detail_queryset(), pk=pk)
        serializer = CourseReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        updated = review_course(
            course=course,
            decision=serializer.validated_data["decision"],
            rejection_reason=serializer.validated_data.get("rejection_reason", ""),
        )
        detailed = _course_detail_queryset().get(pk=updated.pk)
        return Response(
            CourseDetailSerializer(detailed, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )