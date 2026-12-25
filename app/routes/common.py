"""Peças partilhadas pelas rotas: dependências anotadas e paginação."""
from typing import Annotated, Any

from fastapi import Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_admin, get_current_superadmin, get_current_user
from app.models.user import User
from app.schemas.standard_responses import OperationResponse, Pagination

DB = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
AdminUser = Annotated[User, Depends(get_current_admin)]
SuperadminUser = Annotated[User, Depends(get_current_superadmin)]


class PageParams:
    def __init__(self, page: int = Query(1, ge=1), limit: int = Query(50, ge=1, le=500)):
        self.page = page
        self.limit = limit


Page = Annotated[PageParams, Depends()]


def page_response(
    message: str, schema: type[BaseModel], result: tuple[list[Any], int], params: PageParams
) -> OperationResponse:
    rows, total = result
    return OperationResponse(
        message=message,
        data=[schema.model_validate(row) for row in rows],
        pagination=Pagination(
            page=params.page, limit=params.limit, total=total, pages=-(-total // params.limit)
        ),
    )
