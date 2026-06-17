from app.core.correlation import get_or_create_request_id


def test_uses_existing_request_id() -> None:
    assert get_or_create_request_id("abc-123") == "abc-123"


def test_generates_request_id_when_missing() -> None:
    request_id = get_or_create_request_id(None)

    assert request_id
    assert request_id != get_or_create_request_id(None)
