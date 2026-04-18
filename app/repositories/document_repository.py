from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.base_repository import BaseRepository
from app.models.document import Document

class DocumentRepository(BaseRepository[Document]):
    def __init__(self):
        super().__init__(Document)
