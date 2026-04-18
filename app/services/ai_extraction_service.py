from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.document import Document, AIExtraction
from app.repositories.document_repository import DocumentRepository, AIExtractionRepository


# 📄 Document Service
class DocumentService:

    def __init__(self):
        self.repo = DocumentRepository()

    def create(self, db: Session, data):
        doc = Document(**data.model_dump())
        return self.repo.create(db, doc)

    def get(self, db: Session, doc_id):
        doc = self.repo.get(db, doc_id)
        if not doc:
            raise HTTPException(404, "Document not found")
        return doc

    def get_all(self, db: Session):
        return self.repo.get_all(db)

    def delete(self, db: Session, doc_id):
        doc = self.repo.get(db, doc_id)
        if not doc:
            raise HTTPException(404, "Document not found")
        self.repo.delete(db, doc)
        return {"message": "Deleted"}


# 🤖 AI Service
class AIExtractionService:

    def __init__(self):
        self.repo = AIExtractionRepository()

    def create(self, db: Session, data):
        item = AIExtraction(**data.model_dump())
        return self.repo.create(db, item)

    def get(self, db: Session, item_id):
        item = self.repo.get(db, item_id)
        if not item:
            raise HTTPException(404, "Extraction not found")
        return item

    def get_by_document(self, db: Session, document_id):
        return self.repo.get_by_document(db, document_id)

    def get_all(self, db: Session):
        return self.repo.get_all(db)

    def delete(self, db: Session, item_id):
        item = self.repo.get(db, item_id)
        if not item:
            raise HTTPException(404, "Extraction not found")
        self.repo.delete(db, item)
        return {"message": "Deleted"}