from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel, UUIDModel


class InstructorProfile(UUIDModel, TimeStampedModel):
    """
    Non-exclusive instructor capability attached to an existing User account.
    Every instructor remains a regular learner on the platform.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        SUSPENDED = "suspended", "Suspended"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="instructor_profile",
    )
    headline = models.CharField(max_length=160)
    bio = models.TextField()
    expertise = models.CharField(max_length=255)
    website_url = models.URLField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_instructor_profiles",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "instructor profile"
        verbose_name_plural = "instructor profiles"
        ordering = ["-created_at"]

    @property
    def is_approved(self) -> bool:
        return self.status == self.Status.APPROVED

    def __str__(self) -> str:
        return f"{self.user.email} ({self.status})"