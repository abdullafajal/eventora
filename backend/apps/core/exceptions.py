"""One error shape for the whole API: {"detail": str, "errors": {field: [messages]}}."""

from typing import Any

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


class BusinessRuleError(Exception):
    """Raised by services when a request is valid but not allowed right now."""

    def __init__(self, message: str, status_code: int = status.HTTP_409_CONFLICT) -> None:
        if not isinstance(message, str):
            raise TypeError("message must be a string")
        if not isinstance(status_code, int) or isinstance(status_code, bool):
            raise TypeError("status_code must be an integer")

        super().__init__(message)
        self.message = message
        self.status_code = status_code


def api_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    if isinstance(exc, BusinessRuleError):
        return Response({"detail": exc.message, "errors": {}}, status=exc.status_code)
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(serializers.as_serializer_error(exc))

    response = exception_handler(exc, context)
    if response is None:
        return None  # Unexpected errors become a plain 500 with no internal details.

    if isinstance(exc, ValidationError):
        errors = response.data
        if isinstance(errors, list):
            errors = {"non_field_errors": errors}
        response.data = {"detail": "Please correct the errors below.", "errors": errors}
    else:
        response.data = {"detail": str(response.data.get("detail", "Error")), "errors": {}}
    return response
