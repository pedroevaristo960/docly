from typing import TypeVar, Generic, Type, Any
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

ModelType = TypeVar("ModelType")

class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    async def create(self, db: AsyncSession, obj_in: Any) -> ModelType:
        db.add(obj_in)
        await db.commit()
        await db.refresh(obj_in)
        return obj_in

    async def get_by_id(self, db: AsyncSession, id: int) -> ModelType | None:
        result = await db.execute(select(self.model).filter(self.model.id == id))
        return result.scalars().first()

    async def get_page(
        self, db: AsyncSession, *conditions, page: int = 1, limit: int = 50
    ) -> tuple[list[ModelType], int]:
        """Devolve (registos da página, total), do mais recente para o mais antigo."""
        total = await db.scalar(select(func.count()).select_from(self.model).where(*conditions))
        result = await db.execute(
            select(self.model)
            .where(*conditions)
            .order_by(self.model.id.desc())
            .offset((page - 1) * limit)
            .limit(limit)
        )
        return list(result.scalars().all()), total or 0

    async def update(self, db: AsyncSession, db_obj: ModelType) -> ModelType:
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, db_obj: ModelType):
        await db.delete(db_obj)
        await db.commit()
