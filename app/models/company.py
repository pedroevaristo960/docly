from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, String, Integer, Enum
from sqlalchemy.sql import func

from app.models.base import Base

class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True
    )

    plan: Mapped[str] = mapped_column(
        Enum("free", "pro", "business", name="company_plans"),
        nullable=False,
        default="free",
        index=True
    )

    subscription_status: Mapped[str] = mapped_column(
        Enum(
            "active",
            "canceled",
            "past_due",
            "trialing",
            "incomplete",
            name="subscription_status_enum"
        ),
        nullable=False,
        default="incomplete",
        index=True
    )

    stripe_customer_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        index=True
    )

    stripe_subscription_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    users = relationship(
        "User",
        back_populates="company",
        cascade="all, delete-orphan"
    )

    invoices = relationship(
        "Invoice",
        back_populates="company",
        cascade="all, delete-orphan"
    )

    documents = relationship(
        "Document",
        back_populates="company",
        cascade="all, delete-orphan"
    )