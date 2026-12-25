"""Tipos partilhados pelos schemas (espelham os enums da base de dados)."""
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal
from typing import Annotated, Literal

from pydantic import AfterValidator, Field

UserRole = Literal["superadmin", "admin", "member"]
CompanyPlan = Literal["free", "pro", "business"]
SubscriptionStatus = Literal["active", "canceled", "past_due", "trialing", "incomplete"]
DocumentStatus = Literal["pending", "processing", "completed", "failed"]
OCRJobStatus = Literal["pending", "processing", "completed", "failed"]
InvoiceStatusName = Literal["uploaded", "ocr_done", "ai_done", "processed", "failed", "needs_review"]


def _round_2(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def to_naive_utc(value: datetime) -> datetime:
    """As colunas de data das faturas não têm fuso horário; guardamos sempre UTC."""
    if value.tzinfo is None:
        return value
    return value.astimezone(timezone.utc).replace(tzinfo=None)


# Numeric(12, 2) na base de dados: no máximo 10 dígitos inteiros.
Money = Annotated[Decimal, Field(gt=-(10**10) + 1, lt=10**10 - 1), AfterValidator(_round_2)]
Confidence = Annotated[Decimal, Field(ge=0, le=1)]
UtcDateTime = Annotated[datetime, AfterValidator(to_naive_utc)]
