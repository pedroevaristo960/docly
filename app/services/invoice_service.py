from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from datetime import datetime
from app.models.invoice import Invoice
from app.repositories.invoice_repository import InvoiceRepository
from app.core.errors import NotFoundError

class InvoiceService:
    def __init__(self):
        self.repo = InvoiceRepository()

    async def create(self, db: AsyncSession, data) -> Invoice:
        invoice = Invoice(**data.model_dump())
        return await self.repo.create(db, invoice)

    async def get_by_id(self, db: AsyncSession, invoice_id: int) -> Invoice:
        invoice = await self.repo.get_by_id(db, invoice_id)
        if not invoice:
            raise NotFoundError("Fatura não encontrada")
        return invoice

    async def get_all(self, db: AsyncSession) -> list[Invoice]:
        return await self.repo.get_all(db)

    async def get_all_with_filters(self, db: AsyncSession, filters: dict, page: int = 1, limit: int = 50) -> list[Invoice]:
        """
        Listar faturas com filtros avançados.
        
        Filters:
        - company_id: int
        - status: str
        - date_from: datetime
        - date_to: datetime
        - min_total: float
        - max_total: float
        """
        query = select(Invoice)
        conditions = []
        
        if filters.get("company_id"):
            conditions.append(Invoice.company_id == filters["company_id"])
        
        if filters.get("status"):
            conditions.append(Invoice.status == filters["status"])
        
        if filters.get("date_from"):
            conditions.append(Invoice.issue_date >= filters["date_from"])
        
        if filters.get("date_to"):
            conditions.append(Invoice.issue_date <= filters["date_to"])
        
        if filters.get("min_total") is not None:
            conditions.append(Invoice.total >= filters["min_total"])
        
        if filters.get("max_total") is not None:
            conditions.append(Invoice.total <= filters["max_total"])
        
        if conditions:
            query = query.where(and_(*conditions))
        
        # Paginação
        offset = (page - 1) * limit
        query = query.offset(offset).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()

    async def update_by_id(self, db: AsyncSession, invoice_id: int, data) -> Invoice:
        invoice = await self.get_by_id(db, invoice_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(invoice, key, value)
        return await self.repo.update(db, invoice)

    async def delete_by_id(self, db: AsyncSession, invoice_id: int):
        invoice = await self.get_by_id(db, invoice_id)
        await self.repo.delete(db, invoice)
        return {"message": "Fatura apagada"}

    async def get_by_company(self, db: AsyncSession, company_id: int) -> list[Invoice]:
        # Needs to be implemented in repository, fallback to returning all for now
        invoices = await self.repo.get_all(db)
        return [i for i in invoices if i.company_id == company_id]
