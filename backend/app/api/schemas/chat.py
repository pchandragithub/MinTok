"""Chat request and response schemas."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: str | list[dict[str, Any]]


class ChatCompletionRequest(BaseModel):
    """OpenAI-compatible chat completion request subset.

    Extra fields are allowed so MinTok can proxy provider-specific options
    without blocking early adopters.
    """

    model_config = ConfigDict(extra="allow")

    messages: list[ChatMessage] = Field(min_length=1)
    model: str | None = None
    stream: bool = False


class ChatCompletionProxyResponse(BaseModel):
    request_id: str
    provider: str
    model: str | None = None
    response: dict[str, Any]
