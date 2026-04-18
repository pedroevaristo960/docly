# services/document_service.py
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.document import Document
from app.repositories.document_repository import DocumentRepository


class DocumentService:

    def __init__(self):
        self.repo = DocumentRepository()

    def create_document(self, db: Session, data):
        document = Document(**data.model_dump())
        return self.repo.create(db, document)

    def get_document(self, db: Session, document_id: int):
        doc = self.repo.get_by_id(db, document_id)

        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        return doc

    def get_all_documents(self, db: Session):
        return self.repo.get_all(db)

    def get_documents_by_company(self, db: Session, company_id: int):
        return self.repo.get_by_company(db, company_id)

    def update_document(self, db: Session, document_id: int, data):
        doc = self.repo.get_by_id(db, document_id)

        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(doc, k, v)

        return self.repo.update(db, doc)

    def delete_document(self, db: Session, document_id: int):
        doc = self.repo.get_by_id(db, document_id)

        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        self.repo.delete(db, doc)
        return {"message": "Document deleted"}

    def delete_all_documents(self, db: Session):
        self.repo.delete_all(db)
        return {"message": "All documents deleted"}