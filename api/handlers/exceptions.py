from fastapi import Request
from fastapi.responses import JSONResponse

from core.exceptions.base import AppError, NotFoundError

ERROR_STATUS_CODES = {NotFoundError: 404}


async def app_exception_handler(
    _: Request,
    exc: AppError,
) -> JSONResponse:

    status_code = next(
        (status for error_type, status in ERROR_STATUS_CODES.items() if isinstance(exc, error_type)),
        500,
    )

    return JSONResponse(
        status_code=status_code,
        content={
            "error_code": exc.code,
            "detail": str(exc),
        },
    )
