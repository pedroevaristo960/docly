from sqlalchemy import Column, Integer, String, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class InvoiceItem(Base):
  __tablename__ = "invoice_items"

  id = Column(Integer, primary_key=True, index=True)

  invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=False)

  description = Column(String, nullable=False)

  quantity = Column(Numeric(12, 2), default=1)
  unit_price = Column(Numeric(12, 2), default=0)
  total = Column(Numeric(12, 2), default=0)

  category = Column(String, nullable=True)  # melhora muito o SaaS

  invoice = relationship("Invoice", back_populates="items")