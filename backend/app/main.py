"""FastAPI application entry point."""

from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response

from app.api.routes import chat_completions, health
from app.core.correlation import REQUEST_ID_HEADER, get_or_create_request_id
from app.core.errors import MinTokError
from app.gateway.error_mapper import mintok_error_handler, unhandled_error_handler


def create_app() -> FastAPI:
    app = FastAPI(
        title="MinTok Backend",
        version="0.1.0",
        description="Transparent AI gateway proxy for Phase 1.",
    )

    app.add_exception_handler(MinTokError, mintok_error_handler)
    app.add_exception_handler(Exception, unhandled_error_handler)
    app.middleware("http")(correlation_id_middleware)
    app.include_router(health.router)
    app.include_router(chat_completions.router)
    return app


async def correlation_id_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    request_id = get_or_create_request_id(request.headers.get(REQUEST_ID_HEADER))
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers[REQUEST_ID_HEADER] = request_id
    return response


app = create_app()
