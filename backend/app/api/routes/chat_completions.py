"""Chat completions proxy route."""

from fastapi import APIRouter, Depends, Request

from app.api.schemas.chat import ChatCompletionRequest, ChatCompletionProxyResponse
from app.core.config import Settings, get_settings
from app.gateway.proxy_service import ProxyService

router = APIRouter(prefix="/v1", tags=["chat"])


@router.post("/chat/completions", response_model=ChatCompletionProxyResponse)
async def chat_completions(
    body: ChatCompletionRequest,
    request: Request,
    settings: Settings = Depends(get_settings),
) -> ChatCompletionProxyResponse:
    payload = body.model_dump(exclude_none=True, mode="json")
    service = ProxyService(settings)
    provider_response = await service.chat_completions(payload)
    return ChatCompletionProxyResponse(
        request_id=request.state.request_id,
        provider=service.provider_name,
        model=payload.get("model") or settings.default_model,
        response=provider_response,
    )
