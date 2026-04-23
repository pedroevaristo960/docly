# schemas/document.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentBase(BaseModel):
    company_id: int
    uploaded_by_user_id: Optional[int] = None
    filename: str
    file_type: str
    storage_path: str
    text_id: Optional[str] = None
    status: str = "pending"


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    filename: Optional[str] = None
    file_type: Optional[str] = None
    storage_path: Optional[str] = None
    text_id: Optional[str] = None
    status: Optional[str] = None


class DocumentResponse(DocumentBase):
    id: int
    text_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True