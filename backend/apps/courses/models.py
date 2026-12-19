from decimal import Decimal

from django.db import models
from django.db.models import Q
from django.utils.text import slugify

from apps.common.models import TimeStampedModel, UUIDModel

from .validators import thumbnail_extension_validator, validate_thumbnail_file_size


class Course(UUIDModel, TimeStampedModel):
    """Core course entity authored by an approved InstructorProfile."""

    class Language(models.TextChoices):
        ARABIC = "ar", "Arabic"
        ENGLISH = "en", "English"

    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"
        ALL_LEVELS = "all_levels", "All Levels"

    class Currency(models.TextChoices):
        USD = "USD", "US Dollar"
        YER = "YER", "Yemeni Rial"
        SAR = "SAR", "Saudi Riyal"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PENDING_REVIEW = "pending_review", "Pending Review"
        PUBLISHED = "published", "Published"
        REJECTED = "rejected", "Rejected"
        ARCHIVED = "archived", "Archived"

    instructor = models.ForeignKey(
        "instructors.InstructorProfile",
        on_delete=models.PROTECT,
        related_name="courses",
    )
    category = models.ForeignKey(
        "catalog.Category",
        on_delete=models.PROTECT,
        related_name="courses",
    )
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)
    subtitle = models.CharField(max_length=240, blank=True, default="")
    description = models.TextField(blank=True, default="")
    learning_outcomes = models.JSONField(default=list, blank=True)
    requirements = models.JSONField(default=list, blank=True)
    language = models.CharField(
        max_length=10,
        choices=Language.choices,
        default=Language.ARABIC,
    )
    level = models.CharField(
        max_length=20,
        choices=Level.choices,
        default=Level.ALL_LEVELS,
    )
    thumbnail = models.ImageField(
        upload_to="courses/thumbnails/",
        blank=True,
        null=True,
        validators=[thumbnail_extension_validator, validate_thumbnail_file_size],
    )
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    currency = models.CharField(
        max_length=3,
        choices=Currency.choices,
        default=Currency.USD,
    )
    is_free = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    rejection_reason = models.TextField(blank=True, default="")
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "course"
        verbose_name_plural = "courses"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(price__gte=Decimal("0.00")),
                name="course_price_non_negative",
            ),
            models.CheckConstraint(
                condition=Q(is_free=False) | Q(price=Decimal("0.00")),
                name="course_free_must_be_zero_price",
            ),
        ]
        indexes = [
            models.Index(
                fields=["status", "published_at"],
                name="course_status_published_idx",
            ),
            models.Index(
                fields=["status", "category", "language", "level"],
                name="course_discovery_facets_idx",
            ),
            models.Index(
                fields=["status", "is_free", "price"],
                name="course_pricing_filter_idx",
            ),
        ]

    def save(self, *args, **kwargs) -> None:
        if not self.slug:
            base = slugify(self.title)[:180]
            self.slug = base or f"course-{str(self.id)[:8]}"
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.title} ({self.status})"


class Section(UUIDModel, TimeStampedModel):
    """Ordered curriculum section belonging to a Course."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="sections",
    )
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True, default="")
    order = models.PositiveIntegerField()

    class Meta:
        verbose_name = "section"
        verbose_name_plural = "sections"
        ordering = ["order", "created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["course", "order"],
                deferrable=models.Deferrable.DEFERRED,
                name="unique_section_order_per_course",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.course.title} — {self.order}. {self.title}"


class Lesson(UUIDModel, TimeStampedModel):
    """Ordered instructional unit inside a Section."""

    class LessonType(models.TextChoices):
        VIDEO = "video", "Video"
        ARTICLE = "article", "Article"

    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name="lessons",
    )
    title = models.CharField(max_length=180)
    lesson_type = models.CharField(
        max_length=20,
        choices=LessonType.choices,
        default=LessonType.ARTICLE,
    )
    content = models.TextField(blank=True, default="")
    is_preview = models.BooleanField(default=False)
    duration_seconds = models.PositiveIntegerField(default=0)
    order = models.PositiveIntegerField()

    class Meta:
        verbose_name = "lesson"
        verbose_name_plural = "lessons"
        ordering = ["order", "created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["section", "order"],
                deferrable=models.Deferrable.DEFERRED,
                name="unique_lesson_order_per_section",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.section.title} — {self.order}. {self.title}"