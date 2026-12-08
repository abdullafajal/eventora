from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files import File
from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    r"^\+?[0-9][0-9\s-]{6,17}$", "Enter a valid phone number (7-18 digits)."
)


def validate_image_size(file: File) -> None:
    if not isinstance(file, File):
        raise TypeError("file must be a File")

    if file.size > settings.MAX_IMAGE_UPLOAD_BYTES:
        raise ValidationError("Image must be 5 MB or smaller.")
