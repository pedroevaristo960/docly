from sqlalchemy.ext.asyncio import AsyncSession
from app.models.ai_extraction import AIExtraction
from app.repositories.ai_extraction_repository import AIExtractionRepository
from app.core.errors import NotFoundError

class AIExtractionService:
    def __init__(self):
        self.repo = AIExtractionRepository()

    async def create(self, db: AsyncSession, data) -> AIExtraction:
        extraction = AIExtraction(**data.model_dump())
        return await self.repo.create(db, extraction)

    async def get_by_id(self, db: AsyncSession, extraction_id: int) -> AIExtraction:
        extraction = await self.repo.get_by_id(db, extraction_id)
        if not extraction:
            raise NotFoundError("Extração não encontrada")
        return extraction

    async def get_all(self, db: AsyncSession) -> list[AIExtraction]:
        return await self.repo.get_all(db)

    async def update_by_id(self, db: AsyncSession, extraction_id: int, data) -> AIExtraction:
        extraction = await self.get_by_id(db, extraction_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(extraction, key, value)
        return await self.repo.update(db, extraction)

    async def delete_by_id(self, db: AsyncSession, extraction_id: int):
        extraction = await self.get_by_id(db, extraction_id)
        await self.repo.delete(db, extraction)
        return {"message": "Extração apagada com sucesso"}