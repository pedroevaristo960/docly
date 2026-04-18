from sqlalchemy.ext.asyncio import AsyncSession
from app.models.ocr_job import OCRJob
from app.repositories.ocr_job_repository import OCRJobRepository
from app.core.errors import NotFoundError

class OCRJobService:
    def __init__(self):
        self.repo = OCRJobRepository()

    async def create(self, db: AsyncSession, data) -> OCRJob:
        ocr_job = OCRJob(**data.model_dump())
        return await self.repo.create(db, ocr_job)

    async def get_by_id(self, db: AsyncSession, job_id: int) -> OCRJob:
        ocr_job = await self.repo.get_by_id(db, job_id)
        if not ocr_job:
            raise NotFoundError("Trabalho de OCR não encontrado")
        return ocr_job

    async def get_all(self, db: AsyncSession) -> list[OCRJob]:
        return await self.repo.get_all(db)

    async def update_by_id(self, db: AsyncSession, job_id: int, data) -> OCRJob:
        ocr_job = await self.get_by_id(db, job_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(ocr_job, key, value)
        return await self.repo.update(db, ocr_job)

    async def delete_by_id(self, db: AsyncSession, job_id: int):
        ocr_job = await self.get_by_id(db, job_id)
        await self.repo.delete(db, ocr_job)
        return {"message": "Trabalho de OCR apagado com sucesso"}