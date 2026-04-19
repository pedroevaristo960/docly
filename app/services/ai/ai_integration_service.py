import logging
from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.ai.ai_extraction_service import AIExtractionPipeline
from app.services.ai_extraction_service import AIExtractionService
from app.schemas.ai_extraction_schema import AIExtractionCreate
from app.services.invoice_service import InvoiceService
from app.schemas.invoice_schema import InvoiceCreate
from app.services.invoice_item_service import InvoiceItemService
from app.schemas.invoice_item_schema import InvoiceItemCreate

logger = logging.getLogger(__name__)

class AIIntegrationService:
    """
    Acts as the bridge between the raw OCR/AI Extraction pipeline and the core business logic.
    Converts AI JSON output into actual database entities (Invoices, Items).
    """
    def __init__(self):
        self.pipeline = AIExtractionPipeline()
        self.extraction_crud = AIExtractionService()
        self.invoice_service = InvoiceService()
        self.invoice_item_service = InvoiceItemService()

    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            logger.warning(f"Failed to parse date string: {date_str}")
            return None

    async def process_and_save_invoice(
        self,
        db: AsyncSession,
        document_id: int,
        company_id: int,
        ocr_text: str = "",
        image_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes the AI extraction and automatically populates the Invoice tables.
        """
        logger.info(f"Starting end-to-end AI extraction for document {document_id}")
        
        # 1. Run AI Extraction Pipeline
        result = await self.pipeline.process_document(
            ocr_text=ocr_text,
            doc_type="invoice",
            model_type="qwen",
            image_url=image_url
        )
        
        json_data = result["structured_json"]
        
        # 2. Save raw extraction log
        extraction_data = AIExtractionCreate(
            document_id=document_id,
            raw_text=ocr_text,
            structured_json=json_data,
            model_used=result["model_used"],
            confidence=result["confidence"]
        )
        await self.extraction_crud.create(db, extraction_data)

        # 3. Map JSON to Invoice Entity
        invoice_data = InvoiceCreate(
            company_id=company_id,
            document_id=document_id,
            supplier_name=json_data.get("supplier_name"),
            invoice_number=json_data.get("invoice_number"),
            currency=json_data.get("currency") or "USD",
            subtotal=json_data.get("subtotal") or 0.0,
            tax=json_data.get("tax") or 0.0,
            discount=json_data.get("discount") or 0.0,
            total=json_data.get("total") or 0.0,
            issue_date=self._parse_date(json_data.get("invoice_date")),
            ai_model=result["model_used"],
            ai_confidence=result["confidence"],
            status="processed",
            is_verified=False
        )
        
        created_invoice = await self.invoice_service.create(db, invoice_data)
        
        # 4. Map JSON Items to InvoiceItem Entities
        items = json_data.get("items", [])
        created_items = []
        for item in items:
            item_data = InvoiceItemCreate(
                invoice_id=created_invoice.id,
                description=item.get("description") or "Unknown Item",
                quantity=item.get("quantity") or 1.0,
                unit_price=item.get("unit_price") or 0.0,
                total=item.get("total") or 0.0
            )
            created_item = await self.invoice_item_service.create(db, item_data)
            created_items.append(created_item)
            
        logger.info(f"Successfully processed document {document_id} into invoice {created_invoice.id}")
        
        return {
            "invoice": created_invoice,
            "items": created_items,
            "extraction_confidence": result["confidence"],
            "learning_signals": json_data.get("learning_signals")
        }
