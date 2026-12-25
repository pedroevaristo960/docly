from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invoice import Invoice
from app.models.invoice_item import InvoiceItem
from app.repositories.invoice_item_repository import InvoiceItemRepository
from app.services.crud_service import CRUDService


class InvoiceItemService(CRUDService[InvoiceItem]):
    not_found_message = "Item de fatura não encontrado"

    def __init__(self):
        self.repo = InvoiceItemRepository()

    async def company_id_of(self, db: AsyncSession, obj: InvoiceItem) -> int | None:
        return await db.scalar(select(Invoice.company_id).where(Invoice.id == obj.invoice_id))

    @staticmethod
    def build_filters(*, company_id: int | None = None, invoice_id: int | None = None) -> list:
        conditions = []
        if company_id is not None:
            conditions.append(InvoiceItem.invoice_id.in_(select(Invoice.id).where(Invoice.company_id == company_id)))
        if invoice_id is not None:
            conditions.append(InvoiceItem.invoice_id == invoice_id)
        return conditions
