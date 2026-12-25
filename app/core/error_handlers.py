"""
Formato único de erro da API.

`detail` é mantido (além de `message`) para não partir clientes que já
dependiam do formato por omissão do FastAPI.
"""
import logging
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.errors import AppError

logger = logging.getLogger(__name__)

HTTP_ERROR_CODES = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
}


def error_response(
    status_code: int,
    message: str,
    error_code: str,
    errors: dict | None = None,
    headers: dict | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        headers=headers,
        content={
            "success": False,
            "message": message,
            "detail": message,
            "error_code": error_code,
            "errors": errors,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError):
        headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
        return error_response(exc.status_code, exc.message, exc.error_code, headers=headers)

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_error(_: Request, exc: StarletteHTTPException):
        code = HTTP_ERROR_CODES.get(exc.status_code, f"HTTP_{exc.status_code}")
        return error_response(exc.status_code, str(exc.detail), code, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_: Request, exc: RequestValidationError):
        # Só a localização e a mensagem: o valor recebido pode conter uma password.
        errors: dict[str, str] = {}
        for err in exc.errors():
            loc = [str(p) for p in err["loc"]]
            field = ".".join(loc[1:]) or loc[0]
            errors[field] = err["msg"].removeprefix("Value error, ")
        return error_response(422, "Dados inválidos", "VALIDATION_ERROR", errors=errors)

    @app.exception_handler(IntegrityError)
    async def handle_integrity_error(request: Request, exc: IntegrityError):
        logger.warning("Conflito de integridade em %s %s: %s", request.method, request.url.path, exc.orig)
        return error_response(
            409, "A operação entra em conflito com dados existentes ou refere um registo inexistente", "CONFLICT"
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception):
        logger.error("Erro não tratado em %s %s", request.method, request.url.path, exc_info=exc)
        return error_response(500, "Erro interno do servidor", "INTERNAL_ERROR")
