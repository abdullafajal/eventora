import logging
import time
import uuid
from collections.abc import Callable

import sentry_sdk
from django.http import HttpRequest, HttpResponse

from .context import RequestContext, current_context

logger = logging.getLogger("apps.request")


class RequestContextMiddleware:
    """Gives each request an id, exposes it to audit logs and logs the outcome."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        request_id = uuid.uuid4().hex
        token = current_context.set(RequestContext(request=request, request_id=request_id))
        sentry_sdk.set_tag("request_id", request_id)
        started = time.monotonic()
        try:
            response = self.get_response(request)
            # Path only: query strings can contain searched names or emails.
            logger.info(
                "%s %s -> %s (%.0f ms)",
                request.method,
                request.path,
                response.status_code,
                (time.monotonic() - started) * 1000,
            )
        finally:
            current_context.reset(token)
        response["X-Request-ID"] = request_id
        return response
