from django.urls import path

from .views import (
    AdminInstructorApplicationListView,
    AdminInstructorReviewView,
    InstructorApplyView,
    InstructorMeView,
)

urlpatterns = [
    path("apply/", InstructorApplyView.as_view(), name="instructor-apply"),
    path("me/", InstructorMeView.as_view(), name="instructor-me"),
    path(
        "admin/applications/",
        AdminInstructorApplicationListView.as_view(),
        name="instructor-admin-list",
    ),
    path(
        "admin/applications/<uuid:pk>/review/",
        AdminInstructorReviewView.as_view(),
        name="instructor-admin-review",
    ),
]