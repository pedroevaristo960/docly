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