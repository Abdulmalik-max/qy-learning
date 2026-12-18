from django.contrib import admin

from .models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name_en", "name_ar", "slug", "display_order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name_en", "name_ar", "slug")
    prepopulated_fields = {"slug": ("name_en",)}
    ordering = ("display_order", "name_en")
    readonly_fields = ("id", "created_at", "updated_at")