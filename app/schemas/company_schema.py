from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class CompanyBase(BaseModel):
    name: str = Field(..., min_length=2, description="Nome da empresa")
    plan: str = Field("free", description="Plano de subscrição")
    subscription_status: str = Field("incomplete")

class CompanyCreate(CompanyBase):
    pass

class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2)
    plan: Optional[str] = None
    subscription_status: Optional[str] = None

class CompanyResponse(CompanyBase):
    id: int
    stripe_customer_id: Optional[str]
    stripe_subscription_id: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
