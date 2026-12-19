from rest_framework import serializers

from apps.instructors.models import InstructorProfile

from .models import Course, Lesson, Section


class PublicCourseInstructorSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    profile_picture = serializers.ImageField(source="user.profile_picture", read_only=True)

    class Meta:
        model = InstructorProfile
        fields = (
            "id",
            "full_name",
            "profile_picture",
            "headline",
            "expertise",
        )


class PublicLessonSerializer(serializers.ModelSerializer):
    content = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = (
            "id",
            "title",
            "lesson_type",
            "is_preview",
            "duration_seconds",
            "order",
            "content",
        )

    def get_content(self, obj: Lesson) -> str:
        """Expose lesson content strictly for free-preview lessons."""
        if obj.is_preview:
            return obj.content
        return ""


class PublicSectionSerializer(serializers.ModelSerializer):
    lessons = PublicLessonSerializer(many=True, read_only=True)

    class Meta:
        model = Section
        fields = (
            "id",
            "title",
            "description",
            "order",
            "lessons",
        )


class PublicCourseListSerializer(serializers.ModelSerializer):
    category_slug = serializers.CharField(source="category.slug", read_only=True)
    category_name_ar = serializers.CharField(source="category.name_ar", read_only=True)
    category_name_en = serializers.CharField(source="category.name_en", read_only=True)
    instructor = PublicCourseInstructorSerializer(read_only=True)
    section_count = serializers.IntegerField(read_only=True, default=0)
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
            "instructor",
            "language",
            "level",
            "thumbnail",
            "price",
            "currency",
            "is_free",
            "section_count",
            "lesson_count",
            "total_duration_seconds",
            "published_at",
        )


class PublicCourseDetailSerializer(PublicCourseListSerializer):
    sections = PublicSectionSerializer(many=True, read_only=True)

    class Meta(PublicCourseListSerializer.Meta):
        fields = PublicCourseListSerializer.Meta.fields + (
            "description",
            "learning_outcomes",
            "requirements",
            "sections",
        )