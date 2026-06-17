"""Transparent proxy orchestration."""

from typing import Any

from app.core.config import Settings
from app.core.errors import ProviderConfigurationError, UnsupportedFeatureError
from app.providers.base import ChatProvider
from app.providers.openai_provider import OpenAIProvider


class ProxyService:
    """Coordinates the Phase 1 transparent proxy flow."""

    def __init__(
        self,
        settings: Settings,
        provider: ChatProvider | None = None,
    ) -> None:
        self._settings = settings
        self._provider = provider or self._build_provider(settings)

    async def chat_completions(self, payload: dict[str, Any]) -> dict[str, Any]:
        if payload.get("stream") is True:
            raise UnsupportedFeatureError(
                "Streaming is intentionally not supported in Phase 1."
            )

        return await self._provider.chat_completions(payload)

    @property
    def provider_name(self) -> str:
        return self._provider.name

    def _build_provider(self, settings: Settings) -> ChatProvider:
        if settings.provider == "openai":
            return OpenAIProvider(settings)
        raise ProviderConfigurationError(
            f"Unsupported provider '{settings.provider}'.",
            details={"supported_providers": ["openai"]},
        )
