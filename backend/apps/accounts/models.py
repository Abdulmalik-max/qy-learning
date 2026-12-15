import uuid

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone

from .managers import UserManager
from .validators import (
    avatar_extension_validator,
    phone_number_validator,
    validate_avatar_file_size,
)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Core user account for qy-learning.

    Every active user can act as a student immediately.
    Instructor capabilities will attach via a separate InstructorProfile
    in a later milestone rather than a mutually exclusive role enum.
    """

    class Language(models.TextChoices):
        ARABIC = "ar", "Arabic"
        ENGLISH = "en", "English"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    phone_number = models.CharField(
        max_length=30,
        blank=True,
        default="",
        validators=[phone_number_validator],
    )
    profile_picture = models.ImageField(
        upload_to="profiles/avatars/",
        blank=True,
        null=True,
        validators=[avatar_extension_validator, validate_avatar_file_size],
    )
    preferred_language = models.CharField(
        max_length=10,
        choices=Language.choices,
        default=Language.ARABIC,
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        verbose_name = "user"
        verbose_name_plural = "users"
        ordering = ["-date_joined"]
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="unique_lower_email",
            ),
        ]

    def save(self, *args, **kwargs) -> None:
        if self.email:
            self.email = UserManager.normalize_email(self.email)
        super().save(*args, **kwargs)

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self) -> str:
        return self.email