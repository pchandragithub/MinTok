"""Correlation ID helpers."""

from uuid import uuid4

REQUEST_ID_HEADER = "X-Request-ID"


def get_or_create_request_id(value: str | None) -> str:
    """Use caller-provided request ID when present, otherwise generate one."""

    if value and value.strip():
        return value.strip()
    return str(uuid4())
