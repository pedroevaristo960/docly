from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.controllers.invoice_item_controller import InvoiceItemController

router = APIRouter()
controller = InvoiceItemController()


@router.post("/invoice-items")
def create_item(data: dict, db: Session = Depends(get_db)):
    return controller.create(db, data)


@router.get("/invoice-items/{item_id}")
def get_item(item_id: int, db: Session = Depends(get_db)):
    return controller.get_by_id(db, item_id)


@router.get("/invoice-items")
def get_items(db: Session = Depends(get_db)):
    return controller.get_all(db)


@router.get("/invoices/{invoice_id}/items")
def get_by_invoice(invoice_id: int, db: Session = Depends(get_db)):
    return controller.get_by_invoice(db, invoice_id)


@router.put("/invoice-items/{item_id}")
def update_item(item_id: int, data: dict, db: Session = Depends(get_db)):
    return controller.update_by_id(db, item_id, data)


@router.delete("/invoice-items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    return controller.delete_by_id(db, item_id)