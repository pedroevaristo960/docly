from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.invoice import Invoice
from app.repositories.invoice_repository import InvoiceRepository


class InvoiceService:

    def __init__(self):
        self.repo = InvoiceRepository()

    def create_invoice(self, db: Session, data):
        invoice = Invoice(**data.model_dump())
        return self.repo.create(db, invoice)

    def get_invoice(self, db: Session, invoice_id: int):
        inv = self.repo.get_by_id(db, invoice_id)

        if not inv:
            raise HTTPException(status_code=404, detail="Invoice not found")

        return inv

    def get_all_invoices(self, db: Session):
        return self.repo.get_all(db)

    def get_by_company(self, db: Session, company_id: int):
        return self.repo.get_by_company(db, company_id)

    def update_invoice(self, db: Session, invoice_id: int, data):
        inv = self.repo.get_by_id(db, invoice_id)

        if not inv:
            raise HTTPException(status_code=404, detail="Invoice not found")

        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(inv, k, v)

        return self.repo.update(db, inv)

    def delete_invoice(self, db: Session, invoice_id: int):
        inv = self.repo.get_by_id(db, invoice_id)

        if not inv:
            raise HTTPException(status_code=404, detail="Invoice not found")

        self.repo.delete(db, inv)
        return {"message": "Invoice deleted"}