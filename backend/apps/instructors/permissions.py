from django.core.exceptions import ObjectDoesNotExist
from rest_framework.permissions import BasePermission


class IsApprovedInstructor(BasePermission):
    """Allow access only to authenticated users with an approved InstructorProfile."""

    message = "An approved instructor profile is required."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user or not user.is_authenticated:
            return False
        try:
            return user.instructor_profile.is_approved
        except ObjectDoesNotExist:
            return False

