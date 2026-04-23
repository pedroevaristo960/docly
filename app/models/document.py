from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, String, Integer, ForeignKey, Enum
from sqlalchemy.sql import func

from app.models.base import Base

class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    uploaded_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    filename: Mapped[str] = mapped_column(String(255), nullable=False)

    file_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)

    text_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        index=True,
        comment="ID único do texto extraído (OCR/AI)"
    )

    status: Mapped[str] = mapped_column(
        Enum(
            "pending",
            "processing",
            "completed",
            "failed",
            name="document_status"
        ),
        default="pending",
        nullable=False,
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

    ocr_jobs = relationship(
        "OCRJob",
        back_populates="document",
        cascade="all, delete-orphan",
        single_parent=True
    )

    invoice = relationship("Invoice", back_populates="document", uselist=False)

    ai_extractions = relationship(
        "AIExtraction",
        back_populates="document",
        cascade="all, delete-orphan"
    )

    company = relationship("Company", lazy="joined")
    user = relationship("User", lazy="joined")