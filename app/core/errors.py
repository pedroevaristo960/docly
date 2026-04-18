class AppError(Exception):
    """Base para erros da aplicação"""
    pass


class NotFoundError(AppError):
    pass


class BadRequestError(AppError):
    pass