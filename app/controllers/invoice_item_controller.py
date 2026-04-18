from sqlalchemy.orm import Session
from app.services.invoice_item_service import InvoiceItemService


class InvoiceItemController:

    def __init__(self):
        self.service = InvoiceItemService()

    def create(self, db: Session, data):
        return self.service.create_item(db, data)

    def get_by_id(self, db: Session, item_id: int):
        return self.service.get_item(db, item_id)

    def get_by_invoice(self, db: Session, invoice_id: int):
        return self.service.get_by_invoice(db, invoice_id)

    def get_all(self, db: Session):
        return self.service.get_all_items(db)

    def update_by_id(self, db: Session, item_id: int, data):
        return self.service.update_item(db, item_id, data)

    def delete_by_id(self, db: Session, item_id: int):
        return self.service.delete_item(db, item_id)