from sqlalchemy.orm import Session
from app.models.document import Document, AIExtraction


# 📄 Document Repo
class DocumentRepository:

    def create(self, db: Session, doc: Document):
        db.add(doc)
        db.commit()
        db.refresh(doc)
        return doc

    def get(self, db: Session, doc_id):
        return db.query(Document).filter(Document.id == doc_id).first()

    def get_all(self, db: Session):
        return db.query(Document).all()

    def delete(self, db: Session, doc):
        db.delete(doc)
        db.commit()


# 🤖 AI Repo
class AIExtractionRepository:

    def create(self, db: Session, item: AIExtraction):
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    def get(self, db: Session, item_id):
        return db.query(AIExtraction).filter(AIExtraction.id == item_id).first()

    def get_by_document(self, db: Session, document_id):
        return db.query(AIExtraction).filter(
            AIExtraction.document_id == document_id
        ).all()

    def get_all(self, db: Session):
        return db.query(AIExtraction).all()

    def delete(self, db: Session, item):
        db.delete(item)
        db.commit()