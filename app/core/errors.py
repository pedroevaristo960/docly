"""Erros de domínio. Os handlers em `error_handlers.py` convertem-nos em respostas HTTP."""


class AppError(Exception):
    status_code = 500
    error_code = "INTERNAL_ERROR"

    def __init__(self, message: str = "Erro interno"):
        super().__init__(message)
        self.message = message


class BadRequestError(AppError):
    status_code = 400
    error_code = "BAD_REQUEST"


class UnauthorizedError(AppError):
    status_code = 401
    error_code = "UNAUTHORIZED"


class ForbiddenError(AppError):
    status_code = 403
    error_code = "FORBIDDEN"


class NotFoundError(AppError):
    status_code = 404
    error_code = "NOT_FOUND"


class ConflictError(AppError):
    status_code = 409
    error_code = "CONFLICT"


class PayloadTooLargeError(AppError):
    status_code = 413
    error_code = "PAYLOAD_TOO_LARGE"


class UnsupportedFileError(AppError):
    status_code = 400
    error_code = "UNSUPPORTED_FILE"


class AIResponseError(AppError):
    """A IA respondeu, mas com dados inutilizáveis."""
    status_code = 422
    error_code = "AI_INVALID_RESPONSE"


class AIQuotaError(AppError):
    status_code = 429
    error_code = "AI_QUOTA_EXCEEDED"


class AIProviderError(AppError):
    """Falha na comunicação com o fornecedor de IA."""
    status_code = 502
    error_code = "AI_PROVIDER_ERROR"


class AINotConfiguredError(AppError):
    status_code = 503
    error_code = "AI_NOT_CONFIGURED"
