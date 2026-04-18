from pydantic import BaseModel
from typing import Optional


class InvoiceItemBase(BaseModel):
    invoice_id: int
    description: str

    quantity: float = 1
    unit_price: float = 0
    total: float = 0

    category: Optional[str] = None


class InvoiceItemCreate(InvoiceItemBase):
    pass


class InvoiceItemUpdate(BaseModel):
    description: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    total: Optional[float] = None
    category: Optional[str] = None


class InvoiceItemResponse(InvoiceItemBase):
    id: int

    class Config:
        from_attributes = True