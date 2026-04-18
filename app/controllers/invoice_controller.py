from sqlalchemy.orm import Session
from app.services.invoice_service import InvoiceService


class InvoiceController:

    def __init__(self):
        self.service = InvoiceService()

    def create(self, db: Session, data):
        return self.service.create_invoice(db, data)

    def get_by_id(self, db: Session, invoice_id: int):
        return self.service.get_invoice(db, invoice_id)

    def get_all(self, db: Session):
        return self.service.get_all_invoices(db)

    def get_by_company(self, db: Session, company_id: int):
        return self.service.get_by_company(db, company_id)

    def update_by_id(self, db: Session, invoice_id: int, data):
        return self.service.update_invoice(db, invoice_id, data)

    def delete_by_id(self, db: Session, invoice_id: int):
        return self.service.delete_invoice(db, invoice_id)