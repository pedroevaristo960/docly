"""Regras de isolamento entre empresas (multi-tenancy), num único sítio."""
from app.core.errors import BadRequestError, ForbiddenError
from app.models.user import User


def is_superadmin(user: User) -> bool:
    return user.role == "superadmin"


def ensure_company_access(user: User, company_id: int | None) -> None:
    """Falha se o recurso pertencer a uma empresa que não é a do utilizador."""
    if is_superadmin(user):
        return
    if user.company_id is None or user.company_id != company_id:
        raise ForbiddenError("Não tens permissão para aceder a dados de outra empresa")


def company_scope(user: User, requested: int | None = None) -> int | None:
    """
    Empresa pela qual filtrar uma listagem.

    Superadmin: a pedida, ou None (= todas). Restantes: sempre a sua.
    Um utilizador sem empresa é recusado; None significaria ver tudo.
    """
    if is_superadmin(user):
        return requested
    if user.company_id is None:
        raise ForbiddenError("A tua conta ainda não está associada a uma empresa")
    return user.company_id


def company_for_create(user: User, requested: int | None) -> int:
    """Empresa à qual um novo recurso fica associado."""
    company_id = company_scope(user, requested)
    if company_id is None:
        raise BadRequestError("Indica o company_id")
    return company_id
