# schemas/ocr_job.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class OCRJobBase(BaseModel):
    document_id: int
    status: str = "pending"


class OCRJobCreate(OCRJobBase):
    pass


class OCRJobUpdate(BaseModel):
    status: Optional[str] = None
    error_message: Optional[str] = None
    result_text: Optional[str] = None


class OCRJobResponse(OCRJobBase):
    id: int
    error_message: Optional[str]
    result_text: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True