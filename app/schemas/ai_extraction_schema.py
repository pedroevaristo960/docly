from datetime import datetime
from typing import Any, Dict, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

ModelType = Literal["cost-optimized", "fast-model", "accurate-model", "qwen"]


class AIExtractionCreate(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    document_id: int
    raw_text: str
    structured_json: Dict[str, Any]
    model_used: str = Field(..., max_length=100)
    tokens_used: int = Field(0, ge=0)
    confidence: float = Field(..., ge=0, le=1)


class AIExtractionUpdate(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    raw_text: Optional[str] = None
    structured_json: Optional[Dict[str, Any]] = None
    model_used: Optional[str] = Field(None, max_length=100)
    tokens_used: Optional[int] = Field(None, ge=0)
    confidence: Optional[float] = Field(None, ge=0, le=1)


class ProcessDocumentRequest(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    document_id: int
    ocr_text: str = ""
    doc_type: str = "invoice"
    model_type: ModelType = "cost-optimized"
    image_url: Optional[str] = None

    @model_validator(mode="after")
    def require_input(self):
        if not self.ocr_text.strip() and not self.image_url:
            raise ValueError("Indica ocr_text ou image_url")
        return self


class AIExtractionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())

    id: int
    document_id: int
    raw_text: str
    structured_json: Dict[str, Any]
    model_used: str
    tokens_used: int
    confidence: float
    created_at: datetime
