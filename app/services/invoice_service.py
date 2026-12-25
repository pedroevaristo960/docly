from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invoice import Invoice
from app.repositories.invoice_repository import InvoiceRepository
from app.services.crud_service import CRUDService


class InvoiceService(CRUDService[Invoice]):
    not_found_message = "Fatura não encontrada"

    def __init__(self):
        self.repo = InvoiceRepository()

    @staticmethod
    def build_filters(
        *, company_id=None, status=None, date_from=None, date_to=None, min_total=None, max_total=None
    ) -> list:
        conditions = []
        if company_id is not None:
            conditions.append(Invoice.company_id == company_id)
        if status is not None:
            conditions.append(Invoice.status == status)
        if date_from is not None:
            conditions.append(Invoice.issue_date >= date_from)
        if date_to is not None:
            conditions.append(Invoice.issue_date <= date_to)
        if min_total is not None:
            conditions.append(Invoice.total >= min_total)
        if max_total is not None:
            conditions.append(Invoice.total <= max_total)
        return conditions
