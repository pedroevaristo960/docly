"""Operações comuns a todos os recursos, já com verificação de empresa."""
from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.base_repository import BaseRepository
from app.core.errors import NotFoundError
from app.core.permissions import ensure_company_access
from app.models.user import User

ModelType = TypeVar("ModelType")


class CRUDService(Generic[ModelType]):
    repo: BaseRepository[ModelType]
    not_found_message = "Recurso não encontrado"

    async def company_id_of(self, db: AsyncSession, obj: ModelType) -> int | None:
        """Empresa dona do registo. Os recursos filhos resolvem-na pelo pai."""
        return obj.company_id

    async def create(self, db: AsyncSession, data: BaseModel) -> ModelType:
        return await self.repo.create(db, self.repo.model(**data.model_dump()))

    async def get_by_id(self, db: AsyncSession, id: int) -> ModelType:
        obj = await self.repo.get_by_id(db, id)
        if obj is None:
            raise NotFoundError(self.not_found_message)
        return obj

    async def get_for_user(self, db: AsyncSession, id: int, user: User) -> ModelType:
        obj = await self.get_by_id(db, id)
        ensure_company_access(user, await self.company_id_of(db, obj))
        return obj

    async def get_page(self, db: AsyncSession, *conditions: Any, page: int = 1, limit: int = 50):
        return await self.repo.get_page(db, *conditions, page=page, limit=limit)

    async def update(self, db: AsyncSession, obj: ModelType, data: BaseModel) -> ModelType:
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(obj, key, value)
        return await self.repo.update(db, obj)

    async def delete(self, db: AsyncSession, obj: ModelType) -> None:
        await self.repo.delete(db, obj)
