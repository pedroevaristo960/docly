from datetime import datetime
import enum

from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column
from sqlalchemy import Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


class OCRStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class OCRJob(Base):
    __tablename__ = "ocr_jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    status: Mapped[OCRStatus] = mapped_column(
        Enum(OCRStatus),
        default=OCRStatus.pending,
        nullable=False,
        index=True
    )

    error_message: Mapped[str | None] = mapped_column(String(500), nullable=True)

    result_text: Mapped[str | None] = mapped_column(String, nullable=True)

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

    document = relationship("Document", back_populates="ocr_jobs")