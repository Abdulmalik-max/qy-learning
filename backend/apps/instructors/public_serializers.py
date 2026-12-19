from rest_framework import serializers

from apps.courses.models import Course

from .models import InstructorProfile


class PublicInstructorCourseSummarySerializer(serializers.ModelSerializer):
    category_slug = serializers.CharField(source="category.slug", read_only=True)
    category_name_ar = serializers.CharField(source="category.name_ar", read_only=True)
    category_name_en = serializers.CharField(source="category.name_en", read_only=True)
    lesson_count = serializers.IntegerField(read_only=True, default=0)
    total_duration_seconds = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Course
        fields = (
            "id",
            "title",
            "slug",
            "subtitle",
            "category_slug",
            "category_name_ar",
            "category_name_en",
            "language",
            "level",
            "thumbnail",
            "price",
            "currency",
            "is_free",
            "lesson_count",
            "total_duration_seconds",
            "published_at",
        )


class PublicInstructorProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    profile_picture = serializers.ImageField(source="user.profile_picture", read_only=True)
    published_course_count = serializers.SerializerMethodField()
    published_courses = PublicInstructorCourseSummarySerializer(
        source="prefetched_published_courses",
        many=True,
        read_only=True,
    )

    class Meta:
        model = InstructorProfile
        fields = (
            "id",
            "full_name",
            "profile_picture",
            "headline",
            "bio",
            "expertise",
            "website_url",
            "published_course_count",
            "published_courses",
        )

    def get_published_course_count(self, obj: InstructorProfile) -> int:
        courses = getattr(obj, "prefetched_published_courses", None)
        return len(courses) if courses is not None else 0