from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class InvoiceBase(BaseModel):
    company_id: int
    document_id: int

    supplier_name: Optional[str] = None
    supplier_tax_id: Optional[str] = None

    invoice_number: Optional[str] = None
    currency: str = "USD"

    subtotal: float = 0
    tax: float = 0
    discount: float = 0
    total: float

    issue_date: Optional[datetime] = None
    due_date: Optional[datetime] = None

    ai_model: Optional[str] = None
    ai_confidence: Optional[float] = None
    raw_ai_response: Optional[str] = None

    ocr_confidence: Optional[float] = None

    status: str = "uploaded"
    is_verified: bool = False


class InvoiceCreate(InvoiceBase):
    pass


class InvoiceUpdate(BaseModel):
    supplier_name: Optional[str] = None
    supplier_tax_id: Optional[str] = None
    invoice_number: Optional[str] = None

    currency: Optional[str] = None

    subtotal: Optional[float] = None
    tax: Optional[float] = None
    discount: Optional[float] = None
    total: Optional[float] = None

    issue_date: Optional[datetime] = None
    due_date: Optional[datetime] = None

    ai_model: Optional[str] = None
    ai_confidence: Optional[float] = None
    raw_ai_response: Optional[str] = None

    ocr_confidence: Optional[float] = None

    status: Optional[str] = None
    is_verified: Optional[bool] = None


class InvoiceResponse(InvoiceBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True