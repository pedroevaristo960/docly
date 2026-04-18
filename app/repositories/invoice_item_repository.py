from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.base_repository import BaseRepository
from app.models.invoice_item import InvoiceItem

class InvoiceItemRepository(BaseRepository[InvoiceItem]):
    def __init__(self):
        super().__init__(InvoiceItem)
