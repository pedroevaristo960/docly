from sqlalchemy.ext.asyncio import AsyncSession
from app.models.invoice_item import InvoiceItem
from app.repositories.invoice_item_repository import InvoiceItemRepository
from app.core.errors import NotFoundError

class InvoiceItemService:
    def __init__(self):
        self.repo = InvoiceItemRepository()

    async def create(self, db: AsyncSession, data) -> InvoiceItem:
        item = InvoiceItem(**data.model_dump())
        return await self.repo.create(db, item)

    async def get_by_id(self, db: AsyncSession, item_id: int) -> InvoiceItem:
        item = await self.repo.get_by_id(db, item_id)
        if not item:
            raise NotFoundError("Item de fatura não encontrado")
        return item

    async def get_all(self, db: AsyncSession) -> list[InvoiceItem]:
        return await self.repo.get_all(db)

    async def update_by_id(self, db: AsyncSession, item_id: int, data) -> InvoiceItem:
        item = await self.get_by_id(db, item_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(item, key, value)
        return await self.repo.update(db, item)

    async def delete_by_id(self, db: AsyncSession, item_id: int):
        item = await self.get_by_id(db, item_id)
        await self.repo.delete(db, item)
        return {"message": "Item apagado com sucesso"}