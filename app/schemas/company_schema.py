# schemas/company.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CompanyBase(BaseModel):
    name: str
    plan: str = "free"
    subscription_status: str = "incomplete"


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: Optional[str] = None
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