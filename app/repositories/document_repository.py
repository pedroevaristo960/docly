# repositories/document_repository.py
from sqlalchemy.orm import Session
from app.models.document import Document


class DocumentRepository:

    def create(self, db: Session, document: Document):
        db.add(document)
        db.commit()
        db.refresh(document)
        return document

    def get_by_id(self, db: Session, document_id: int):
        return db.query(Document).filter(Document.id == document_id).first()

    def get_all(self, db: Session):
        return db.query(Document).all()

    def get_by_company(self, db: Session, company_id: int):
        return db.query(Document).filter(Document.company_id == company_id).all()

    def delete(self, db: Session, document: Document):
        db.delete(document)
        db.commit()

    def update(self, db: Session, document: Document):
        db.commit()
        db.refresh(document)
        return document

    def delete_all(self, db: Session):
        db.query(Document).delete()
        db.commit()