from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.base_repository import BaseRepository
from app.models.invoice import Invoice

class InvoiceRepository(BaseRepository[Invoice]):
    def __init__(self):
        super().__init__(Invoice)

    async def get_by_company(self, db: AsyncSession, company_id: int) -> list[Invoice]:
        result = await db.execute(select(Invoice).filter(Invoice.company_id == company_id))
        return result.scalars().all()
