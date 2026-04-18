from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime
import uuid


# 📄 Document
class DocumentCreate(BaseModel):
    title: str


class DocumentResponse(BaseModel):
    id: uuid.UUID
    title: str
    created_at: datetime

    class Config:
        from_attributes = True


# 🤖 AI Extraction
class AIExtractionCreate(BaseModel):
    document_id: uuid.UUID
    raw_text: str
    structured_json: Dict
    model_used: str
    tokens_used: int = 0
    confidence: float


class AIExtractionResponse(BaseModel):
    id: uuid.UUID
    document_id: uuid.UUID
    raw_text: str
    structured_json: Dict
    model_used: str
    tokens_used: int
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True