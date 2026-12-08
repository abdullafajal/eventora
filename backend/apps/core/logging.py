import logging

from .context import current_context


class RequestIdFilter(logging.Filter):
    """Adds the current request id to every log line ("-" outside a request)."""

    def filter(self, record: logging.LogRecord) -> bool:
        context = current_context.get()
        record.request_id = context.request_id if context else "-"
        return True
