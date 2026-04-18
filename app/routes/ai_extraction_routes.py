from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.controllers.document_controller import DocumentController, AIExtractionController

router = APIRouter()

doc_controller = DocumentController()
ai_controller = AIExtractionController()


# 📄 Document Routes
@router.post("/documents")
def create_document(data: dict, db: Session = Depends(get_db)):
    return doc_controller.create(db, data)


@router.get("/documents/{doc_id}")
def get_document(doc_id, db: Session = Depends(get_db)):
    return doc_controller.get(db, doc_id)


@router.get("/documents")
def get_documents(db: Session = Depends(get_db)):
    return doc_controller.get_all(db)


@router.delete("/documents/{doc_id}")
def delete_document(doc_id, db: Session = Depends(get_db)):
    return doc_controller.delete(db, doc_id)


# 🤖 AI Routes
@router.post("/ai-extractions")
def create_extraction(data: dict, db: Session = Depends(get_db)):
    return ai_controller.create(db, data)


@router.get("/ai-extractions/{item_id}")
def get_extraction(item_id, db: Session = Depends(get_db)):
    return ai_controller.get(db, item_id)


@router.get("/ai-extractions")
def get_all_extractions(db: Session = Depends(get_db)):
    return ai_controller.get_all(db)


@router.get("/documents/{document_id}/ai-extractions")
def get_by_document(document_id, db: Session = Depends(get_db)):
    return ai_controller.get_by_document(db, document_id)


@router.delete("/ai-extractions/{item_id}")
def delete_extraction(item_id, db: Session = Depends(get_db)):
    return ai_controller.delete(db, item_id)