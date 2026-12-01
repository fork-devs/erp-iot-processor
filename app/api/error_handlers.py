import logging
from typing import Any, Dict
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.i18n import localize_http_error, resolve_locale, translate

logger = logging.getLogger(__name__)


def create_problem_detail(
    type_uri: str,
    title: str,
    status_code: int,
    detail: str,
    extra: Dict[str, Any] = None,
    locale: str = "en",
) -> JSONResponse:
    content = {
        "type": type_uri,
        "title": title,
        "status": status_code,
        "detail": detail,
    }
    if extra:
        content.update(extra)

    return JSONResponse(
        status_code=status_code,
        content=content,
        media_type="application/problem+json",
        headers={"Content-Language": locale},
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
        locale = resolve_locale(request.headers.get("accept-language"))
        title, detail = localize_http_error(exc.status_code, str(exc.detail), locale)
        return create_problem_detail(
            type_uri="https://erp-automotive.pe/errors/http-error",
            title=title,
            status_code=exc.status_code,
            detail=detail,
            locale=locale,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        locale = resolve_locale(request.headers.get("accept-language"))
        title, detail = localize_http_error(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            translate("error.validation.detail", locale),
            locale,
        )
        return create_problem_detail(
            type_uri="https://erp-automotive.pe/errors/validation-error",
            title=title,
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=detail,
            extra={"invalid_params": exc.errors()},
            locale=locale,
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.error(f"Unhandled server error: {exc}", exc_info=True)
        locale = resolve_locale(request.headers.get("accept-language"))
        title, detail = localize_http_error(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            translate("error.internal.detail", locale),
            locale,
        )
        return create_problem_detail(
            type_uri="https://erp-automotive.pe/errors/internal-server-error",
            title=title,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            locale=locale,
        )
