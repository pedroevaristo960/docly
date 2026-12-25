from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.types import CompanyPlan, SubscriptionStatus


class CompanyBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, description="Nome da empresa")
    plan: CompanyPlan = "free"
    subscription_status: SubscriptionStatus = "incomplete"


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    plan: Optional[CompanyPlan] = Field(None, description="Só superadmin")
    subscription_status: Optional[SubscriptionStatus] = Field(None, description="Só superadmin")


class UpdatePlanRequest(BaseModel):
    plan: CompanyPlan
    subscription_status: Optional[SubscriptionStatus] = None
    stripe_subscription_id: Optional[str] = Field(None, max_length=255)


class CompanyResponse(CompanyBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    stripe_customer_id: Optional[str] = None
    stripe_subscription_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
