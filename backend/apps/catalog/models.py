from django.db import models
from django.utils.text import slugify

from apps.common.models import TimeStampedModel, UUIDModel


class Category(UUIDModel, TimeStampedModel):
    """Bilingual course category taxonomy managed by platform administrators."""

    slug = models.SlugField(max_length=120, unique=True)
    name_ar = models.CharField(max_length=120, unique=True)
    name_en = models.CharField(max_length=120, unique=True)
    description_ar = models.TextField(blank=True, default="")
    description_en = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "category"
        verbose_name_plural = "categories"
        ordering = ["display_order", "name_en"]

    def save(self, *args, **kwargs) -> None:
        if not self.slug and self.name_en:
            self.slug = slugify(self.name_en)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.name_en} / {self.name_ar}"