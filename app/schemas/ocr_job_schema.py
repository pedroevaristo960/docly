from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.types import OCRJobStatus


class OCRJobCreate(BaseModel):
    document_id: int
    status: OCRJobStatus = "pending"


class OCRJobUpdate(BaseModel):
    status: Optional[OCRJobStatus] = None
    error_message: Optional[str] = Field(None, max_length=500)
    result_text: Optional[str] = None


class OCRJobResponse(OCRJobCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    error_message: Optional[str] = None
    result_text: Optional[str] = None
    created_at: datetime
    updated_at: datetime
