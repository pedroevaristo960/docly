from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from decimal import Decimal

from app.schemas.response_formatters import format_currency, format_datetime_iso, format_percentage


class InvoiceBase(BaseModel):
    company_id: int
    document_id: int

    supplier_name: Optional[str] = None
    supplier_tax_id: Optional[str] = None

    invoice_number: Optional[str] = None
    currency: str = "USD"

    subtotal: Decimal | float = 0
    tax: Decimal | float = 0
    discount: Decimal | float = 0
    total: Decimal | float

    issue_date: Optional[datetime] = None
    due_date: Optional[datetime] = None

    ai_model: Optional[str] = None
    ai_confidence: Optional[Decimal | float] = None
    raw_ai_response: Optional[str] = None

    ocr_confidence: Optional[Decimal | float] = None

    status: str = "uploaded"
    is_verified: bool = False

    @field_validator("total")
    @classmethod
    def validate_total_positive(cls, v):
        if v < 0:
            raise ValueError("Total must be >= 0")
        return v

    @field_validator("issue_date", "due_date")
    @classmethod
    def validate_dates_not_future(cls, v):
        if v and v > datetime.utcnow():
            raise ValueError("Dates cannot be in the future")
        return v


class InvoiceCreate(InvoiceBase):
    pass


class InvoiceUpdate(BaseModel):
    supplier_name: Optional[str] = None
    supplier_tax_id: Optional[str] = None
    invoice_number: Optional[str] = None

    currency: Optional[str] = None

    subtotal: Optional[Decimal | float] = None
    tax: Optional[Decimal | float] = None
    discount: Optional[Decimal | float] = None
    total: Optional[Decimal | float] = None

    issue_date: Optional[datetime] = None
    due_date: Optional[datetime] = None

    ai_model: Optional[str] = None
    ai_confidence: Optional[Decimal | float] = None
    raw_ai_response: Optional[str] = None

    ocr_confidence: Optional[Decimal | float] = None

    status: Optional[str] = None
    is_verified: Optional[bool] = None


class InvoiceResponse(BaseModel):
    """Response formatada para frontend com strings para valores monetários."""
    
    id: int
    company_id: int
    document_id: int

    supplier_name: Optional[str] = None
    supplier_tax_id: Optional[str] = None

    invoice_number: Optional[str] = None
    currency: str

    subtotal: str  # "1234.56" ao invés de 1234.56
    tax: str
    discount: str
    total: str

    issue_date: Optional[str] = None  # ISO8601
    due_date: Optional[str] = None    # ISO8601

    ai_model: Optional[str] = None
    ai_confidence: Optional[str] = None  # "95.50"
    raw_ai_response: Optional[str] = None

    ocr_confidence: Optional[str] = None

    status: str
    is_verified: bool

    created_at: str  # ISO8601
    updated_at: str  # ISO8601

    class Config:
        from_attributes = True

    @classmethod
    def from_orm(cls, obj):
        """Serializar dados do ORM com formatação correta."""
        return cls(
            id=obj.id,
            company_id=obj.company_id,
            document_id=obj.document_id,
            supplier_name=obj.supplier_name,
            supplier_tax_id=obj.supplier_tax_id,
            invoice_number=obj.invoice_number,
            currency=obj.currency,
            subtotal=format_currency(obj.subtotal),
            tax=format_currency(obj.tax),
            discount=format_currency(obj.discount),
            total=format_currency(obj.total),
            issue_date=format_datetime_iso(obj.issue_date),
            due_date=format_datetime_iso(obj.due_date),
            ai_model=obj.ai_model,
            ai_confidence=format_percentage(obj.ai_confidence),
            raw_ai_response=obj.raw_ai_response,
            ocr_confidence=format_percentage(obj.ocr_confidence),
            status=obj.status.value if hasattr(obj.status, "value") else str(obj.status),
            is_verified=obj.is_verified,
            created_at=format_datetime_iso(obj.created_at),
            updated_at=format_datetime_iso(obj.updated_at),
        )