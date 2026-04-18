from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    name: str = Field(..., min_length=2, message="O nome deve ter pelo menos 2 caracteres")
    email: EmailStr = Field(..., description="Email válido do utilizador")
    role: str = Field("member", description="Regra do utilizador: admin ou member")
    company_id: Optional[int] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="A senha deve ter pelo menos 8 caracteres")


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=8)
    role: Optional[str] = None
    company_id: Optional[int] = None


class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True