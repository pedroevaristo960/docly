from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.controllers.invoice_controller import InvoiceController

router = APIRouter()
controller = InvoiceController()


@router.post("/invoices")
def create_invoice(data: dict, db: Session = Depends(get_db)):
    return controller.create(db, data)


@router.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    return controller.get_by_id(db, invoice_id)


@router.get("/invoices")
def get_invoices(db: Session = Depends(get_db)):
    return controller.get_all(db)


@router.get("/companies/{company_id}/invoices")
def get_by_company(company_id: int, db: Session = Depends(get_db)):
    return controller.get_by_company(db, company_id)


@router.put("/invoices/{invoice_id}")
def update_invoice(invoice_id: int, data: dict, db: Session = Depends(get_db)):
    return controller.update_by_id(db, invoice_id, data)


@router.delete("/invoices/{invoice_id}")
def delete_invoice(invoice_id: int, db: Session = Depends(get_db)):
    return controller.delete_by_id(db, invoice_id)