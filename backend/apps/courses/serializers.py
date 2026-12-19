from decimal import Decimal

from rest_framework import serializers

from apps.catalog.models import Category

from .models import Course, Lesson, Section
from .services import evaluate_course_readiness


class LessonSerializer(serializers.ModelSerializer):
    section_id = serializers.UUIDField(source="section.id", read_only=True)

    class Meta:
        model = Lesson
        fields = (
            "id",
            "section_id",
            "title",
            "lesson_type",
            "content",
            "is_preview",
            "duration_seconds",
            "order",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "section_id", "order", "created_at", "updated_at")


class LessonWriteSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=180)
    lesson_type = serializers.ChoiceField(
        choices=Lesson.LessonType.choices,
        required=False,
        default=Lesson.LessonType.ARTICLE,
    )
    content = serializers.CharField(required=False, allow_blank=True, default="")
    is_preview = serializers.BooleanField(required=False, default=False)
    duration_seconds = serializers.IntegerField(min_value=0, required=False, default=0)

    def validate_title(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Lesson title cannot be blank.")
        return cleaned


class SectionSerializer(serializers.ModelSerializer):
    course_id = serializers.UUIDField(source="course.id", read_only=True)
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Section
        fields = (
            "id",
            "course_id",
            "title",
            "description",
            "order",
            "lessons",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "course_id", "order", "lessons", "created_at", "updated_at")


class SectionWriteSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=180)
    description = serializers.CharField(required=False, allow_blank=True, default="")

    def validate_title(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Section title cannot be blank.")
        return cleaned


class CourseListSerializer(serializers.ModelSerializer):
    category_name_ar = serializers.CharField(source="category.name_ar", read_only=True)
    category_name_en = serializers.CharField(source="category.name_en", read_only=True)
    instructor_name = serializers.CharField(
        source="instructor.user.full_name",
        read_only=True,
    )
    section_count = serializers.SerializerMethodField()
    lesson_count = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = (
            "id",
            "title",
            "slug",
            "subtitle",
            "category",
            "category_name_ar",
            "category_name_en",
            "instructor_name",
            "language",
            "level",
            "thumbnail",
            "price",
            "currency",
            "is_free",
            "status",
            "rejection_reason",
            "section_count",
            "lesson_count",
            "published_at",
            "created_at",
            "updated_at",
        )

    def get_section_count(self, obj: Course) -> int:
        annotated = getattr(obj, "annotated_section_count", None)
        return annotated if annotated is not None else obj.sections.count()

    def get_lesson_count(self, obj: Course) -> int:
        annotated = getattr(obj, "annotated_lesson_count", None)
        if annotated is not None:
            return annotated
        return Lesson.objects.filter(section__course=obj).count()


class CourseDetailSerializer(CourseListSerializer):
    sections = SectionSerializer(many=True, read_only=True)
    readiness_issues = serializers.SerializerMethodField()

    class Meta(CourseListSerializer.Meta):
        fields = CourseListSerializer.Meta.fields + (
            "description",
            "learning_outcomes",
            "requirements",
            "sections",
            "readiness_issues",
        )

    def get_readiness_issues(self, obj: Course) -> list[str]:
        return evaluate_course_readiness(obj)


class CourseCreateSerializer(serializers.Serializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.filter(is_active=True),
    )
    title = serializers.CharField(max_length=180)
    subtitle = serializers.CharField(max_length=240, required=False, allow_blank=True, default="")
    description = serializers.CharField(required=False, allow_blank=True, default="")
    learning_outcomes = serializers.ListField(
        child=serializers.CharField(max_length=240),
        required=False,
        default=list,
    )
    requirements = serializers.ListField(
        child=serializers.CharField(max_length=240),
        required=False,
        default=list,
    )
    language = serializers.ChoiceField(
        choices=Course.Language.choices,
        required=False,
        default=Course.Language.ARABIC,
    )
    level = serializers.ChoiceField(
        choices=Course.Level.choices,
        required=False,
        default=Course.Level.ALL_LEVELS,
    )
    price = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
        default=Decimal("0.00"),
    )
    currency = serializers.ChoiceField(
        choices=Course.Currency.choices,
        required=False,
        default=Course.Currency.USD,
    )
    is_free = serializers.BooleanField(required=False, default=False)

    def validate_title(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Course title is required.")
        return cleaned


class CourseUpdateSerializer(serializers.Serializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.filter(is_active=True),
        required=False,
    )
    title = serializers.CharField(max_length=180, required=False)
    subtitle = serializers.CharField(max_length=240, required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True)
    learning_outcomes = serializers.ListField(
        child=serializers.CharField(max_length=240),
        required=False,
    )
    requirements = serializers.ListField(
        child=serializers.CharField(max_length=240),
        required=False,
    )
    language = serializers.ChoiceField(choices=Course.Language.choices, required=False)
    level = serializers.ChoiceField(choices=Course.Level.choices, required=False)
    thumbnail = serializers.ImageField(required=False, allow_null=True)
    price = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
    )
    currency = serializers.ChoiceField(choices=Course.Currency.choices, required=False)
    is_free = serializers.BooleanField(required=False)

    def validate_title(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Course title cannot be blank.")
        return cleaned


class ReorderSerializer(serializers.Serializer):
    ordered_ids = serializers.ListField(
        child=serializers.UUIDField(),
        allow_empty=False,
    )


class CourseReviewSerializer(serializers.Serializer):
    decision = serializers.ChoiceField(choices=["approve", "reject", "archive"])
    rejection_reason = serializers.CharField(required=False, allow_blank=True, default="")

    def validate(self, attrs: dict) -> dict:
        if attrs["decision"] == "reject" and not attrs.get("rejection_reason", "").strip():
            raise serializers.ValidationError(
                {"rejection_reason": ["A rejection reason is required when rejecting a course."]}
            )
        return attrs