from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.types import DocumentStatus


class DocumentCreate(BaseModel):
    company_id: Optional[int] = Field(None, description="Por omissão, a empresa do utilizador")
    uploaded_by_user_id: Optional[int] = None
    filename: str = Field(..., min_length=1, max_length=255)
    file_type: str = Field(..., max_length=100)
    storage_path: str = Field(..., max_length=500)
    text_id: Optional[str] = Field(None, max_length=255)
    status: DocumentStatus = "pending"


class DocumentUpdate(BaseModel):
    filename: Optional[str] = Field(None, min_length=1, max_length=255)
    file_type: Optional[str] = Field(None, max_length=100)
    storage_path: Optional[str] = Field(None, max_length=500)
    text_id: Optional[str] = Field(None, max_length=255)
    status: Optional[DocumentStatus] = None


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    uploaded_by_user_id: Optional[int] = None
    filename: str
    file_type: str
    storage_path: str
    text_id: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
