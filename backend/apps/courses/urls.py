from django.urls import path

from .views import (
    AdminCourseListView,
    AdminCourseReviewView,
    StudioCourseDetailView,
    StudioCourseListCreateView,
    StudioCourseSubmitView,
    StudioLessonCreateView,
    StudioLessonDetailView,
    StudioLessonReorderView,
    StudioSectionCreateView,
    StudioSectionDetailView,
    StudioSectionReorderView,
)

urlpatterns = [
    path("courses/", StudioCourseListCreateView.as_view(), name="studio-courses"),
    path("courses/<uuid:pk>/", StudioCourseDetailView.as_view(), name="studio-course-detail"),
    path(
        "courses/<uuid:pk>/submit/",
        StudioCourseSubmitView.as_view(),
        name="studio-course-submit",
    ),
    path(
        "courses/<uuid:course_pk>/sections/",
        StudioSectionCreateView.as_view(),
        name="studio-section-create",
    ),
    path(
        "courses/<uuid:course_pk>/sections/reorder/",
        StudioSectionReorderView.as_view(),
        name="studio-section-reorder",
    ),
    path(
        "courses/<uuid:course_pk>/sections/<uuid:section_pk>/",
        StudioSectionDetailView.as_view(),
        name="studio-section-detail",
    ),
    path(
        "courses/<uuid:course_pk>/sections/<uuid:section_pk>/lessons/",
        StudioLessonCreateView.as_view(),
        name="studio-lesson-create",
    ),
    path(
        "courses/<uuid:course_pk>/sections/<uuid:section_pk>/lessons/reorder/",
        StudioLessonReorderView.as_view(),
        name="studio-lesson-reorder",
    ),
    path(
        "courses/<uuid:course_pk>/lessons/<uuid:lesson_pk>/",
        StudioLessonDetailView.as_view(),
        name="studio-lesson-detail",
    ),
    path("admin/courses/", AdminCourseListView.as_view(), name="studio-admin-courses"),
    path(
        "admin/courses/<uuid:pk>/review/",
        AdminCourseReviewView.as_view(),
        name="studio-admin-course-review",
    ),
]