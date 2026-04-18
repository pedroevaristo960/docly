# routes/document_routes.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.document_service import DocumentService
from app.schemas.document import DocumentCreate, DocumentUpdate

router = APIRouter()
service = DocumentService()


@router.post("/documents")
def create_document(data: DocumentCreate, db: Session = Depends(get_db)):
    return service.create_document(db, data)


@router.get("/documents/{document_id}")
def get_document(document_id: int, db: Session = Depends(get_db)):
    return service.get_document(db, document_id)


@router.get("/documents")
def get_documents(db: Session = Depends(get_db)):
    return service.get_all_documents(db)


@router.get("/companies/{company_id}/documents")
def get_by_company(company_id: int, db: Session = Depends(get_db)):
    return service.get_documents_by_company(db, company_id)


@router.put("/documents/{document_id}")
def update_document(document_id: int, data: DocumentUpdate, db: Session = Depends(get_db)):
    return service.update_document(db, document_id, data)


@router.delete("/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    return service.delete_document(db, document_id)


@router.delete("/documents")
def delete_all_documents(db: Session = Depends(get_db)):
    return service.delete_all_documents(db)