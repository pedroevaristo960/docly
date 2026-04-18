from sqlalchemy.orm import Session
from app.models.invoice_item import InvoiceItem


class InvoiceItemRepository:

    def create(self, db: Session, item: InvoiceItem):
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    def get_by_id(self, db: Session, item_id: int):
        return db.query(InvoiceItem).filter(InvoiceItem.id == item_id).first()

    def get_by_invoice(self, db: Session, invoice_id: int):
        return db.query(InvoiceItem).filter(
            InvoiceItem.invoice_id == invoice_id
        ).all()

    def get_all(self, db: Session):
        return db.query(InvoiceItem).all()

    def delete(self, db: Session, item: InvoiceItem):
        db.delete(item)
        db.commit()

    def update(self, db: Session, item: InvoiceItem):
        db.commit()
        db.refresh(item)
        return item