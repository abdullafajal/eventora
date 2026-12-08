"""Sentry error reporting. Does nothing unless SENTRY_DSN is set."""

import os

import sentry_sdk


def init_sentry(*, environment: str) -> None:
    if not isinstance(environment, str):
        raise TypeError("environment must be a string")

    dsn = os.environ.get("SENTRY_DSN", "")
    if not dsn:
        return

    sentry_sdk.init(
        dsn=dsn,
        environment=environment,
        traces_sample_rate=float(os.environ.get("SENTRY_TRACES_SAMPLE_RATE", "0")),
        # Never send participant or account data to Sentry.
        send_default_pii=False,
        max_request_body_size="never",
        include_local_variables=False,
    )
