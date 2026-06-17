from typing import Any

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app


def test_health_endpoint() -> None:
    app = create_app()
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_requires_provider_api_key() -> None:
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: _settings_without_api_key()
    client = TestClient(app)

    response = client.post(
        "/v1/chat/completions",
        headers={"X-Request-ID": "test-request"},
        json={"messages": [{"role": "user", "content": "Hello"}]},
    )

    assert response.status_code == 500
    assert response.headers["X-Request-ID"] == "test-request"
    assert response.json()["error"]["code"] == "provider_configuration_error"


def test_streaming_is_explicitly_unsupported() -> None:
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: _settings_with_api_key()
    client = TestClient(app)

    response = client.post(
        "/v1/chat/completions",
        json={
            "messages": [{"role": "user", "content": "Hello"}],
            "stream": True,
        },
    )

    assert response.status_code == 501
    assert response.json()["error"]["code"] == "unsupported_feature"


def _settings_without_api_key() -> Any:
    from app.core.config import Settings

    return Settings(openai_api_key=None)


def _settings_with_api_key() -> Any:
    from app.core.config import Settings

    return Settings(openai_api_key="test-key")
