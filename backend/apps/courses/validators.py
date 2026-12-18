from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator

thumbnail_extension_validator = FileExtensionValidator(
    allowed_extensions=["jpg", "jpeg", "png", "webp"],
)

MAX_THUMBNAIL_SIZE_BYTES = 3 * 1024 * 1024  # 3 MB


def validate_thumbnail_file_size(file) -> None:
    if file.size > MAX_THUMBNAIL_SIZE_BYTES:
        raise ValidationError("Course thumbnail must be 3 MB or smaller.")