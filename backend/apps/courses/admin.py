from django.contrib import admin

from .models import Course, Lesson, Section


class SectionInline(admin.TabularInline):
    model = Section
    extra = 0
    fields = ("order", "title", "description")
    ordering = ("order",)


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 0
    fields = ("order", "title", "lesson_type", "is_preview", "duration_seconds")
    ordering = ("order",)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "instructor",
        "category",
        "language",
        "price",
        "currency",
        "is_free",
        "status",
        "created_at",
    )
    list_filter = ("status", "language", "level", "is_free", "currency")
    search_fields = ("title", "slug", "instructor__user__email")
    readonly_fields = ("id", "created_at", "updated_at", "published_at")
    raw_id_fields = ("instructor", "category")
    inlines = [SectionInline]


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "order", "created_at")
    search_fields = ("title", "course__title")
    raw_id_fields = ("course",)
    inlines = [LessonInline]