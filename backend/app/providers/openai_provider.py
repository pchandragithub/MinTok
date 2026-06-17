"""OpenAI provider adapter."""

from typing import Any

import httpx

from app.core.config import Settings
from app.core.errors import ProviderConfigurationError, ProviderRequestError
from app.providers.base import ChatProvider


class OpenAIProvider(ChatProvider):
    """OpenAI-compatible provider adapter."""

    name = "openai"

    def __init__(self, settings: Settings) -> None:
        self._api_key = settings.openai_api_key
        self._base_url = settings.openai_base_url.rstrip("/")
        self._timeout = settings.request_timeout_seconds
        self._default_model = settings.default_model

    async def chat_completions(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._api_key:
            raise ProviderConfigurationError(
                "MINTOK_OPENAI_API_KEY is required for the OpenAI provider."
            )

        request_payload = dict(payload)
        request_payload["model"] = request_payload.get("model") or self._default_model

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{self._base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type": "application/json",
                    },
                    json=request_payload,
                )
        except httpx.TimeoutException as exc:
            raise ProviderRequestError(
                "The upstream provider request timed out.",
                status_code=504,
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderRequestError(
                "The upstream provider request failed before a response was received.",
                status_code=502,
                details={"reason": str(exc)},
            ) from exc

        if response.is_error:
            raise ProviderRequestError(
                "The upstream provider returned an error.",
                status_code=response.status_code,
                details=_safe_json(response),
            )

        return response.json()


def _safe_json(response: httpx.Response) -> dict[str, Any]:
    try:
        body = response.json()
        if isinstance(body, dict):
            return body
        return {"body": body}
    except ValueError:
        return {"body": response.text}
