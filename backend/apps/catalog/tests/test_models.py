import uuid

import pytest
from django.core.management import call_command
from django.db import IntegrityError, transaction

from apps.catalog.models import Category


@pytest.mark.django_db
class TestCategoryModelAndSeed:
    def test_create_category_auto_generates_slug(self):
        category = Category.objects.create(
            name_en="Cloud Architecture",
            name_ar="هندسة الحوسبة السحابية",
            display_order=10,
        )

        assert isinstance(category.id, uuid.UUID)
        assert category.slug == "cloud-architecture"
        assert category.is_active is True
        assert str(category) == "Cloud Architecture / هندسة الحوسبة السحابية"

    def test_duplicate_category_slug_rejected(self):
        Category.objects.create(
            slug="web-dev",
            name_en="Web Development",
            name_ar="تطوير الويب",
        )

        with pytest.raises(IntegrityError):
            with transaction.atomic():
                Category.objects.create(
                    slug="web-dev",
                    name_en="Another Web Dev",
                    name_ar="تطوير ويب آخر",
                )

    def test_seed_categories_command_is_idempotent(self):
        call_command("seed_categories")
        first_count = Category.objects.count()
        assert first_count == 6

        # Running a second time must not duplicate categories
        call_command("seed_categories")
        assert Category.objects.count() == first_count