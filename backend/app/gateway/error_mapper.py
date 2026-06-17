"""Provider error mapping."""

from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.correlation import REQUEST_ID_HEADER
from app.core.errors import MinTokError


async def mintok_error_handler(request: Request, exc: MinTokError) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
            "request_id": request_id,
        },
        headers={REQUEST_ID_HEADER: request_id},
    )


async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "")
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "internal_server_error",
                "message": "An unexpected error occurred.",
                "details": {},
            },
            "request_id": request_id,
        },
        headers={REQUEST_ID_HEADER: request_id},
    )
