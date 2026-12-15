from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, RegexValidator

phone_number_validator = RegexValidator(
    regex=r"^\+?[0-9\s\-]{7,20}$",
    message="Enter a valid phone number (7–20 digits, optional leading +, spaces, or hyphens).",
)

avatar_extension_validator = FileExtensionValidator(
    allowed_extensions=["jpg", "jpeg", "png", "webp"],
)

MAX_AVATAR_SIZE_BYTES = 2 * 1024 * 1024  


def validate_avatar_file_size(file) -> None:
    if file.size > MAX_AVATAR_SIZE_BYTES:
        raise ValidationError("Profile picture must be 2 MB or smaller.")