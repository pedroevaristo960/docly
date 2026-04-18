from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.base_repository import BaseRepository
from app.models.ocr_job import OcrJob

class OcrJobRepository(BaseRepository[OcrJob]):
    def __init__(self):
        super().__init__(OcrJob)
