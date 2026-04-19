from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime


# 📄 Document
class DocumentCreate(BaseModel):
    title: str


class DocumentResponse(BaseModel):
    id: int
    title: str
    created_at: datetime

    class Config:
        from_attributes = True


# 🤖 AI Extraction
class AIExtractionCreate(BaseModel):
    document_id: int
    raw_text: str
    structured_json: Dict
    model_used: str
    tokens_used: int = 0
    confidence: float


class AIExtractionUpdate(BaseModel):
    document_id: Optional[int] = None
    raw_text: Optional[str] = None
    structured_json: Optional[Dict] = None
    model_used: Optional[str] = None
    tokens_used: Optional[int] = None
    confidence: Optional[float] = None

class ProcessDocumentRequest(BaseModel):
    document_id: int
    ocr_text: str = ""
    doc_type: str = "invoice"
    model_type: str = "qwen"
    image_url: Optional[str] = None


class AIExtractionResponse(BaseModel):
    id: int
    document_id: int
    raw_text: str
    structured_json: Dict
    model_used: str
    tokens_used: int
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True