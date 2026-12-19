from django.urls import path

from .public_views import (
    PublicCourseDetailView,
    PublicCourseListView,
    PublicFeaturedCoursesView,
)

urlpatterns = [
    path("", PublicCourseListView.as_view(), name="public-course-list"),
    path("featured/", PublicFeaturedCoursesView.as_view(), name="public-course-featured"),
    path("<slug:slug>/", PublicCourseDetailView.as_view(), name="public-course-detail"),
]