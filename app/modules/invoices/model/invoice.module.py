from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class InvoiceStatus(str, enum.Enum):
    uploaded = "uploaded"
    ocr_done = "ocr_done"
    ai_done = "ai_done"
    processed = "processed"
    failed = "failed"
    needs_review = "needs_review"


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)

    supplier_name = Column(String, nullable=True)
    supplier_tax_id = Column(String, nullable=True)

    invoice_number = Column(String, nullable=True)

    currency = Column(String(3), default="USD")

    subtotal = Column(Numeric(12, 2), default=0)
    tax = Column(Numeric(12, 2), default=0)
    discount = Column(Numeric(12, 2), default=0)
    total = Column(Numeric(12, 2), nullable=False)

    issue_date = Column(DateTime, nullable=True)
    due_date = Column(DateTime, nullable=True)

    ai_model = Column(String, nullable=True)
    ai_confidence = Column(Numeric(5, 4), nullable=True)
    raw_ai_response = Column(String, nullable=True)

    ocr_confidence = Column(Numeric(5, 4), nullable=True)

    status = Column(Enum(InvoiceStatus), default=InvoiceStatus.uploaded)

    is_verified = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    company = relationship("Company", back_populates="invoices")
    document = relationship("Document", back_populates="invoice")
    items = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete-orphan")