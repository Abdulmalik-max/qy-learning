from django.utils.text import slugify
from rest_framework import serializers

from .models import Category


class CategorySerializer(serializers.ModelSerializer):
    slug = serializers.SlugField(max_length=120, required=False, allow_blank=True)

    class Meta:
        model = Category
        fields = (
            "id",
            "slug",
            "name_ar",
            "name_en",
            "description_ar",
            "description_en",
            "is_active",
            "display_order",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate(self, attrs: dict) -> dict:
        slug_val = attrs.get("slug", "")
        name_en = attrs.get("name_en") or (self.instance.name_en if self.instance else "")
        if not slug_val and name_en and self.instance is None:
            attrs["slug"] = slugify(name_en)

        candidate_slug = attrs.get("slug")
        if candidate_slug:
            qs = Category.objects.filter(slug=candidate_slug)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"slug": ["A category with this slug already exists."]}
                )
        return attrs

class PublicCategorySerializer(serializers.ModelSerializer):
    published_course_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Category
        fields = (
            "id",
            "slug",
            "name_ar",
            "name_en",
            "description_ar",
            "description_en",
            "display_order",
            "published_course_count",
        )