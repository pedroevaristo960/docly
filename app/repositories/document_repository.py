from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.base_repository import BaseRepository
from app.models.document import Document

class DocumentRepository(BaseRepository[Document]):
    def __init__(self):
        super().__init__(Document)

    async def get_by_company(self, db: AsyncSession, company_id: int) -> list[Document]:
        result = await db.execute(select(Document).filter(Document.company_id == company_id))
        return result.scalars().all()
