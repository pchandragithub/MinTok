"""Base provider adapter interface."""

from abc import ABC, abstractmethod
from typing import Any


class ChatProvider(ABC):
    """Provider adapter interface for chat completions."""

    name: str

    @abstractmethod
    async def chat_completions(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Send a chat completion request to the provider."""
