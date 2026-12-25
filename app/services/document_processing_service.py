"""Fluxo completo: ficheiro carregado → análise por IA → extração + fatura + itens."""
import asyncio
import logging
import re
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import storage
from app.core.config import get_settings
from app.core.errors import ConflictError
from app.models.ai_extraction import AIExtraction
from app.models.document import Document
from app.models.invoice import Invoice, InvoiceStatus
from app.models.invoice_item import InvoiceItem
from app.services.ai.openai_document_analyzer import OpenAIDocumentAnalyzer
from app.services.document_service import DocumentService

logger = logging.getLogger(__name__)

TOTAL_TOLERANCE = Decimal("0.05")


@dataclass
class ProcessingResult:
    extraction: AIExtraction
    invoice: Invoice
    items: list[InvoiceItem]
    review_reasons: list[str]


def _money(value: float | None) -> Decimal:
    return Decimal(str(value or 0)).quantize(Decimal("0.01"))


def _currency(value: str | None) -> str | None:
    return value.upper() if value and re.fullmatch(r"[A-Za-z]{3}", value) else None


def _date(value: str | None) -> datetime | None:
    try:
        return datetime.strptime(value, "%Y-%m-%d") if value else None
    except ValueError:
        return None


def review_reasons(analysis: dict, threshold: float) -> list[str]:
    """Motivos para um humano rever a fatura antes de confiar nela."""
    summary = analysis["financial_summary"]
    reasons = []
    if (analysis["confidence"] or 0) < threshold:
        reasons.append("Confiança da extração abaixo do limite")
    if summary["total"] is None:
        reasons.append("Total não encontrado")
    elif summary["total"] < 0:
        reasons.append("Total negativo")
    elif summary["subtotal"] is not None:
        expected = _money(summary["subtotal"]) + _money(summary["tax_amount"]) - _money(summary["discount"])
        if abs(expected - _money(summary["total"])) > TOTAL_TOLERANCE:
            reasons.append("Subtotal + imposto - desconto não corresponde ao total")
    if _currency(summary["currency"]) is None:
        reasons.append("Moeda não identificada")
    reasons.extend(analysis["compliance"]["potential_fraud_flags"])
    return reasons


class DocumentProcessingService:
    def __init__(self):
        self.documents = DocumentService()

    async def process(self, db: AsyncSession, document: Document) -> ProcessingResult:
        path = storage.locate(document.storage_path, document.company_id)
        if await self.documents.has_invoice(db, document.id):
            raise ConflictError("Este documento já tem uma fatura. Apaga-a para voltar a processar")
        analyzer = OpenAIDocumentAnalyzer()

        # Reserva atómica: dois pedidos em simultâneo não criam duas faturas.
        claimed = await db.execute(
            self._status_update(document.id, "processing").where(Document.status != "processing")
        )
        await db.commit()
        if claimed.rowcount == 0:
            raise ConflictError("O documento já está a ser processado")

        try:
            content = await asyncio.to_thread(path.read_bytes)
            result = await analyzer.analyze_file(content, storage.detect_mime_type(content))
            return await self._save(db, document.id, document.company_id, result)
        except Exception:
            await db.rollback()
            await db.execute(self._status_update(document.id, "failed"))
            await db.commit()
            raise

    @staticmethod
    def _status_update(document_id: int, status: str):
        return (
            update(Document)
            .where(Document.id == document_id)
            .values(status=status)
            .execution_options(synchronize_session=False)
        )

    async def _save(self, db: AsyncSession, document_id: int, company_id: int, result: dict) -> ProcessingResult:
        """Grava tudo numa única transação."""
        analysis = result["analysis"]
        summary = analysis["financial_summary"]
        confidence = analysis["confidence"] or 0.0
        reasons = review_reasons(analysis, get_settings().AI_REVIEW_THRESHOLD)

        extraction = AIExtraction(
            document_id=document_id,
            raw_text="",  # o modelo lê o ficheiro diretamente, não há texto intermédio
            structured_json=analysis,
            model_used=result["model"],
            tokens_used=result["tokens_used"]["total"] or 0,
            confidence=confidence,
        )
        invoice = Invoice(
            company_id=company_id,
            document_id=document_id,
            supplier_name=analysis["supplier"]["name"],
            supplier_tax_id=analysis["supplier"]["tax_id"],
            invoice_number=analysis["invoice_number"],
            # "" evita o valor por omissão (USD) quando a moeda é desconhecida
            currency=_currency(summary["currency"]) or "",
            subtotal=_money(summary["subtotal"]),
            tax=_money(summary["tax_amount"]),
            discount=_money(summary["discount"]),
            total=_money(summary["total"]),
            issue_date=_date(analysis["issue_date"]),
            due_date=_date(analysis["due_date"]),
            ai_model=result["model"],
            ai_confidence=Decimal(str(round(confidence, 4))),
            status=InvoiceStatus.needs_review if reasons else InvoiceStatus.processed,
            is_verified=False,
        )
        db.add_all([extraction, invoice])
        await db.flush()

        items = [
            InvoiceItem(
                invoice_id=invoice.id,
                description=item["description"] or "Sem descrição",
                quantity=_money(1 if item["quantity"] is None else item["quantity"]),
                unit_price=_money(item["unit_price"]),
                total=_money(item["total"]),
            )
            for item in analysis["items"]
        ]
        db.add_all(items)
        await db.execute(self._status_update(document_id, "completed"))
        await db.flush()
        await db.refresh(extraction)
        await db.commit()
        logger.info("Documento %s processado: fatura %s", document_id, invoice.id)
        return ProcessingResult(extraction, invoice, items, reasons)
