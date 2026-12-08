"""Request context used by audit logging.

A ContextVar is isolated per thread / async task, and the middleware always resets it,
so one request can never see another request's user.
"""

from contextvars import ContextVar
from dataclasses import dataclass

from django.http import HttpRequest


@dataclass(frozen=True)
class RequestContext:
    request: HttpRequest
    request_id: str


current_context: ContextVar[RequestContext | None] = ContextVar("request_context", default=None)
