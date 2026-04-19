from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.base_repository import BaseRepository
from app.models.ocr_job import OCRJob

class OCRJobRepository(BaseRepository[OCRJob]):
    def __init__(self):
        super().__init__(OCRJob)
