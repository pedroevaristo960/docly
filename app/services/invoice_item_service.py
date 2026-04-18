from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.invoice_item import InvoiceItem
from app.repositories.invoice_item_repository import InvoiceItemRepository


class InvoiceItemService:

    def __init__(self):
        self.repo = InvoiceItemRepository()

    def create_item(self, db: Session, data):
        item = InvoiceItem(**data.model_dump())
        return self.repo.create(db, item)

    def get_item(self, db: Session, item_id: int):
        item = self.repo.get_by_id(db, item_id)

        if not item:
            raise HTTPException(status_code=404, detail="Item not found")

        return item

    def get_by_invoice(self, db: Session, invoice_id: int):
        return self.repo.get_by_invoice(db, invoice_id)

    def get_all_items(self, db: Session):
        return self.repo.get_all(db)

    def update_item(self, db: Session, item_id: int, data):
        item = self.repo.get_by_id(db, item_id)

        if not item:
            raise HTTPException(status_code=404, detail="Item not found")

        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(item, k, v)

        return self.repo.update(db, item)

    def delete_item(self, db: Session, item_id: int):
        item = self.repo.get_by_id(db, item_id)

        if not item:
            raise HTTPException(status_code=404, detail="Item not found")

        self.repo.delete(db, item)
        return {"message": "Item deleted"}