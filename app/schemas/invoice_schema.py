from datetime import datetime, timedelta, timezone
from typing import Annotated, Optional

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator

from app.schemas.response_formatters import format_currency, format_datetime_iso, format_percentage
from app.schemas.types import Confidence, InvoiceStatusName, Money, UtcDateTime


def _not_in_future(value: datetime) -> datetime:
    # Um dia de tolerância, por causa dos fusos horários à frente de UTC.
    if value > datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=1):
        raise ValueError("A data de emissão não pode estar no futuro")
    return value


IssueDate = Annotated[UtcDateTime, AfterValidator(_not_in_future)]
Currency = Annotated[str, Field(pattern=r"^[A-Za-z]{3}$"), AfterValidator(str.upper)]


class InvoiceCreate(BaseModel):
    company_id: Optional[int] = Field(None, description="Por omissão, a empresa do utilizador")
    document_id: int

    supplier_name: Optional[str] = None
    supplier_tax_id: Optional[str] = None
    invoice_number: Optional[str] = None
    currency: Currency = "USD"

    subtotal: Money = Field(default=0, validate_default=True)
    tax: Money = Field(default=0, validate_default=True)
    discount: Money = Field(default=0, validate_default=True)
    total: Money = Field(..., ge=0)

    issue_date: Optional[IssueDate] = None
    due_date: Optional[UtcDateTime] = None

    ai_model: Optional[str] = None
    ai_confidence: Optional[Confidence] = None
    raw_ai_response: Optional[str] = None
    ocr_confidence: Optional[Confidence] = None

    status: InvoiceStatusName = "uploaded"
    is_verified: bool = False


class InvoiceUpdate(BaseModel):
    supplier_name: Optional[str] = None
    supplier_tax_id: Optional[str] = None
    invoice_number: Optional[str] = None
    currency: Optional[Currency] = None

    subtotal: Optional[Money] = None
    tax: Optional[Money] = None
    discount: Optional[Money] = None
    total: Optional[Annotated[Money, Field(ge=0)]] = None

    issue_date: Optional[IssueDate] = None
    due_date: Optional[UtcDateTime] = None

    ai_model: Optional[str] = None
    ai_confidence: Optional[Confidence] = None
    raw_ai_response: Optional[str] = None
    ocr_confidence: Optional[Confidence] = None

    status: Optional[InvoiceStatusName] = None
    is_verified: Optional[bool] = None


class InvoiceResponse(BaseModel):
    """Valores monetários como string ("1234.50") e datas em ISO 8601 UTC."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    document_id: int

    supplier_name: Optional[str] = None
    supplier_tax_id: Optional[str] = None
    invoice_number: Optional[str] = None
    currency: Optional[str] = None

    subtotal: Optional[str] = None
    tax: Optional[str] = None
    discount: Optional[str] = None
    total: str

    issue_date: Optional[str] = None
    due_date: Optional[str] = None

    ai_model: Optional[str] = None
    ai_confidence: Optional[str] = Field(None, description='Percentagem, ex.: "95.50"')
    raw_ai_response: Optional[str] = None
    ocr_confidence: Optional[str] = None

    status: Optional[str] = None
    is_verified: Optional[bool] = None

    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @field_validator("subtotal", "tax", "discount", "total", mode="before")
    @classmethod
    def _money(cls, value):
        return value if isinstance(value, str) else format_currency(value)

    @field_validator("ai_confidence", "ocr_confidence", mode="before")
    @classmethod
    def _percentage(cls, value):
        return value if isinstance(value, str) else format_percentage(value)

    @field_validator("issue_date", "due_date", "created_at", "updated_at", mode="before")
    @classmethod
    def _date(cls, value):
        return value if isinstance(value, str) else format_datetime_iso(value)

    @field_validator("status", mode="before")
    @classmethod
    def _status(cls, value):
        return getattr(value, "value", value)
