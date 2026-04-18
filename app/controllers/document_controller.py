# controllers/document_controller.py
from sqlalchemy.orm import Session

from app.services.document_service import DocumentService
from app.schemas.document_schema import DocumentCreate, DocumentUpdate


class DocumentController:

    def __init__(self):
        self.service = DocumentService()

    def create(self, db: Session, data: DocumentCreate):
        return self.service.create_document(db, data)

    def get_by_id(self, db: Session, document_id: int):
        return self.service.get_document(db, document_id)

    def get_all(self, db: Session):
        return self.service.get_all_documents(db)

    def get_by_company(self, db: Session, company_id: int):
        return self.service.get_documents_by_company(db, company_id)

    def update_by_id(self, db: Session, document_id: int, data: DocumentUpdate):
        return self.service.update_document(db, document_id, data)

    def delete_by_id(self, db: Session, document_id: int):
        return self.service.delete_document(db, document_id)

    def delete_all(self, db: Session):
        return self.service.delete_all_documents(db)