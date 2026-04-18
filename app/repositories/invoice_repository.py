from sqlalchemy.orm import Session
from app.models.invoice import Invoice


class InvoiceRepository:

    def create(self, db: Session, invoice: Invoice):
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        return invoice

    def get_by_id(self, db: Session, invoice_id: int):
        return db.query(Invoice).filter(Invoice.id == invoice_id).first()

    def get_all(self, db: Session):
        return db.query(Invoice).all()

    def get_by_company(self, db: Session, company_id: int):
        return db.query(Invoice).filter(Invoice.company_id == company_id).all()

    def delete(self, db: Session, invoice: Invoice):
        db.delete(invoice)
        db.commit()

    def update(self, db: Session, invoice: Invoice):
        db.commit()
        db.refresh(invoice)
        return invoice