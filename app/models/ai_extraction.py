from datetime import datetime

from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy import Integer, String, DateTime, Float, Text, ForeignKey, JSON
from sqlalchemy.sql import func

from app.models.base import Base


class AIExtraction(Base):
    __tablename__ = "ai_extractions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    document_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    raw_text: Mapped[str] = mapped_column(Text, nullable=False)

    structured_json: Mapped[dict] = mapped_column(JSON, nullable=False)

    model_used: Mapped[str] = mapped_column(String(100), nullable=False)

    tokens_used: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    confidence: Mapped[float] = mapped_column(Float, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    document = relationship("Document", back_populates="ai_extractions")