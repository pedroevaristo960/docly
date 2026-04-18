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
    status: str = "pending"


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    filename: Optional[str] = None
    file_type: Optional[str] = None
    storage_path: Optional[str] = None
    status: Optional[str] = None


class DocumentResponse(DocumentBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True