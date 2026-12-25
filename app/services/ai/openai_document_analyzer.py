"""
Extração de dados financeiros com a OpenAI, a partir de texto, imagem ou PDF.
"""
import base64
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict

from openai import AsyncOpenAI
from pydantic import ValidationError

from app.core.config import get_settings
from app.core.errors import AINotConfiguredError, AIResponseError
from app.schemas.document_analysis_schema import SimpleDocumentAnalysis
from app.services.ai.openai_client import complete

logger = logging.getLogger(__name__)


class OpenAIDocumentAnalyzer:
    SYSTEM_PROMPT = """You are a high-precision financial document extraction engine.

Your task is to analyze invoices, receipts, or billing documents and return structured, validated JSON data.

RULES:
1. Return ONLY valid JSON. No explanations, no markdown, no extra text.
2. Do NOT hallucinate. If a value is not present, return null.
3. Extract values exactly as shown. Do not modify numbers except removing currency symbols.
4. Validate: subtotal + tax_amount - discount ≈ total. If inconsistent, keep originals and flag in compliance.
5. Dates in ISO 8601 (YYYY-MM-DD). If unclear, return null.
6. Detect currency explicitly (USD, EUR, BRL, AOA). If absent, return null.
7. If no items exist, return empty array [].

OUTPUT SCHEMA:
{
  "document_type": "invoice | receipt | unknown",
  "invoice_number": "string or null",
  "issue_date": "YYYY-MM-DD or null",
  "due_date": "YYYY-MM-DD or null",
  "confidence": number between 0 and 1 (overall certainty of the extraction),
  "supplier": {
    "name": "string or null",
    "tax_id": "string or null"
  },
  "financial_summary": {
    "subtotal": number or null,
    "tax_amount": number or null,
    "discount": number or null,
    "total": number or null,
    "currency": "string or null"
  },
  "items": [
    {
      "description": "string",
      "quantity": number or null,
      "unit_price": number or null,
      "total": number or null
    }
  ],
  "compliance": {
    "potential_fraud_flags": ["string array"],
    "recommendations": ["string array"]
  }
}"""

    def __init__(self):
        settings = get_settings()
        if not settings.OPENAI_API_KEY:
            raise AINotConfiguredError("OPENAI_API_KEY não está configurada")
        self.model = settings.OPENAI_MODEL
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def analyze_text(self, text: str, document_type: str = "invoice") -> Dict[str, Any]:
        """Analisa texto puro (ex.: resultado de OCR)."""
        return await self._analyze(f"Analyze this {document_type} document:\n\n{text}", document_type)

    async def analyze_file(
        self, file_bytes: bytes, mime_type: str = "image/png", document_type: str = "invoice"
    ) -> Dict[str, Any]:
        """Analisa uma imagem ou um PDF."""
        data_uri = f"data:{mime_type};base64,{base64.b64encode(file_bytes).decode()}"
        if mime_type == "application/pdf":
            file_part = {"type": "file", "file": {"filename": "document.pdf", "file_data": data_uri}}
        else:
            file_part = {"type": "image_url", "image_url": {"url": data_uri, "detail": "high"}}

        instruction = f"Analyze this {document_type} document and extract all financial data."
        result = await self._analyze([{"type": "text", "text": instruction}, file_part], document_type)
        return {**result, "file_type": mime_type}

    async def _analyze(self, content: str | list, document_type: str) -> Dict[str, Any]:
        raw, usage = await complete(
            self.client,
            model=self.model,
            messages=[
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {"role": "user", "content": content},
            ],
            temperature=0.0,
            max_tokens=16384,
            response_format={"type": "json_object"},
        )
        try:
            analysis = SimpleDocumentAnalysis.model_validate(json.loads(raw))
        except (json.JSONDecodeError, ValidationError) as exc:
            logger.error("Resposta da IA inválida: %s", exc)
            raise AIResponseError("A IA devolveu uma resposta inválida. Tenta novamente") from exc

        return {
            "status": "success",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "analysis": analysis.model_dump(),
            "model": self.model,
            "document_type": document_type,
            "tokens_used": usage,
        }
