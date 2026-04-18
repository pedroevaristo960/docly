from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.base_repository import BaseRepository
from app.models.ai_extraction import AIExtraction

class AIExtractionRepository(BaseRepository[AIExtraction]):
    def __init__(self):
        super().__init__(AIExtraction)
