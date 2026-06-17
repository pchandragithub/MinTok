from typing import Any
import asyncio

from app.core.config import Settings
from app.core.errors import UnsupportedFeatureError
from app.gateway.proxy_service import ProxyService
from app.providers.base import ChatProvider


class FakeProvider(ChatProvider):
    name = "fake"

    async def chat_completions(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"received": payload}


def test_proxy_forwards_chat_payload() -> None:
    service = ProxyService(Settings(), provider=FakeProvider())

    response = asyncio.run(
        service.chat_completions({"messages": [{"role": "user", "content": "Hello"}]})
    )

    assert response["received"]["messages"][0]["content"] == "Hello"


def test_proxy_rejects_streaming_in_phase_one() -> None:
    service = ProxyService(Settings(), provider=FakeProvider())

    try:
        asyncio.run(
            service.chat_completions(
                {"messages": [{"role": "user", "content": "Hello"}], "stream": True}
            )
        )
    except UnsupportedFeatureError:
        return

    raise AssertionError(
        "Expected UnsupportedFeatureError when streaming is requested."
    )
