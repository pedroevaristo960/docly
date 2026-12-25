from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.types import Money


class InvoiceItemCreate(BaseModel):
    invoice_id: int
    description: str = Field(..., min_length=1)
    quantity: Money = Field(default=1, validate_default=True)
    unit_price: Money = Field(default=0, validate_default=True)
    total: Optional[Money] = Field(None, description="Por omissão, quantity × unit_price")
    category: Optional[str] = None

    @model_validator(mode="after")
    def fill_total(self):
        if self.total is None:
            self.total = round(self.quantity * self.unit_price, 2)
        return self


class InvoiceItemUpdate(BaseModel):
    description: Optional[str] = Field(None, min_length=1)
    quantity: Optional[Money] = None
    unit_price: Optional[Money] = None
    total: Optional[Money] = None
    category: Optional[str] = None


class InvoiceItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_id: int
    description: str
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    total: Optional[float] = None
    category: Optional[str] = None
