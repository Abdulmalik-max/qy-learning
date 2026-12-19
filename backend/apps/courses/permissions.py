from rest_framework.permissions import BasePermission

from .models import Course, Lesson, Section


class IsCourseOwner(BasePermission):
    """Ensure the authenticated user owns the target Course, Section, or Lesson."""

    message = "You do not have permission to manage this course."

    def has_object_permission(self, request, view, obj) -> bool:
        if isinstance(obj, Course):
            course = obj
        elif isinstance(obj, Section):
            course = obj.course
        elif isinstance(obj, Lesson):
            course = obj.section.course
        else:
            return False

        return course.instructor.user_id == request.user.id