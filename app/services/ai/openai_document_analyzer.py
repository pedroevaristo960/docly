"""
OpenAI Document Analyzer - High-Precision Financial Document Extraction Engine
Powered by OpenAI GPT-4 (Primary) with fallback support
"""
import logging
import json
from typing import Dict, Any, Optional
from datetime import datetime

from openai import AsyncOpenAI

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class OpenAIDocumentAnalyzer:
    """
    Serviço de análise de documentos financeiros usando OpenAI GPT-4.1.
    Extrai dados estruturados compatíveis com modelos de banco de dados.
    Motor principal: GPT-4-Turbo (backup: GPT-4)
    """

    SYSTEM_PROMPT = """You are a high-precision financial document extraction engine powered by OpenAI GPT-4.

Your task is to analyze invoices, receipts, or billing documents (PDF text or image-extracted text) and return structured, validated data.

This system is used in production. Accuracy is critical."""

    EXTRACTION_PROMPT = """You are a high-precision financial document extraction engine powered by OpenAI GPT-4.1.

Your task is to analyze invoices, receipts, or billing documents (PDF text or image-extracted text) and return structured, validated data.

---

## 🎯 OBJECTIVE

Extract accurate financial and supplier information and return ONLY a valid JSON object.

This system is used in production. Accuracy is critical.

---

## ⚠️ STRICT RULES (NON-NEGOTIABLE)

1. OUTPUT FORMAT
   * Return ONLY valid JSON.
   * No explanations, no markdown, no extra text.

2. NO HALLUCINATION
   * Do NOT infer missing data.
   * If a value is not explicitly present, return null.

3. ACCURACY FIRST
   * Extract values exactly as shown in the document.
   * Do not modify numbers except removing currency symbols.

4. FINANCIAL VALIDATION
   * Ensure consistency:
     subtotal + tax_amount - discount = total
   * If inconsistent:
     * keep original values
     * add note in compliance.recommendations

5. DATE FORMAT
   * Use ISO 8601 format: YYYY-MM-DD
   * If unclear, return null

6. CURRENCY
   * Detect explicitly (USD, EUR, BRL, AOA, etc.)
   * If not present, return null

7. ITEMS
   * If no items exist, return []

---

## 🧾 OUTPUT SCHEMA (MANDATORY)

{
  "document_type": "invoice | receipt | unknown",
  "supplier": {
    "name": "string or null",
    "tax_id": "string or null"
  },
  "financial_summary": {
    "subtotal": "number or null",
    "tax_amount": "number or null",
    "discount": "number or null",
    "total": "number or null",
    "currency": "string or null"
  },
  "items": [
    {
      "description": "string",
      "quantity": "number or null",
      "unit_price": "number or null",
      "total": "number or null"
    }
  ],
  "compliance": {
    "potential_fraud_flags": ["string array"],
    "recommendations": ["string array"]
  }
}

---

## 📥 DOCUMENT TO ANALYZE

{document_content}

---

## 📤 OUTPUT

Return ONLY the JSON object. No other text."""

    def __init__(self):
        """Inicializa o cliente OpenAI com a API key configurada."""
        settings = get_settings()
        if not settings.OPENAI_API_KEY:
            raise ValueError(
                "OPENAI_API_KEY não está configurada. "
                "Adicione OPENAI_API_KEY ao arquivo .env"
            )
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4-turbo"  # Primary model
        self.fallback_model = "gpt-4"  # Fallback
        logger.info(f"OpenAI Document Analyzer inicializado com sucesso (modelo: {self.model})")

    async def analyze_text(self, text: str, document_type: str = "invoice") -> Dict[str, Any]:
        """
        Analisa um documento de texto puro.

        Args:
            text: Conteúdo de texto do documento
            document_type: Tipo de documento (default: "invoice")

        Returns:
            Dict contendo a análise estruturada
        """
        try:
            logger.info(f"Iniciando análise OpenAI de {document_type} (modelo: {self.model})")

            prompt = self.EXTRACTION_PROMPT.replace("{document_content}", text)

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.0,  # Deterministic for financial accuracy
                timeout=60,
            )

            response_text = response.choices[0].message.content.strip()

            # Remover markdown code blocks se existirem
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]

            response_text = response_text.strip()

            # Parse JSON
            analysis_result = json.loads(response_text)

            # Validar estrutura
            self._validate_analysis_structure(analysis_result)

            return {
                "status": "success",
                "timestamp": datetime.utcnow().isoformat(),
                "analysis": analysis_result,
                "model": self.model,
                "document_type": document_type,
            }

        except json.JSONDecodeError as e:
            logger.error(f"Erro ao fazer parse do JSON da resposta: {e}")
            raise ValueError(
                "OpenAI retornou uma resposta inválida. Tente novamente."
            )
        except Exception as e:
            logger.error(f"Erro durante análise de texto: {e}")
            raise

    async def analyze_file(
        self, file_bytes: bytes, mime_type: str = "application/pdf", document_type: str = "invoice"
    ) -> Dict[str, Any]:
        """
        Analisa um documento a partir de bytes (PDF ou imagem).

        Args:
            file_bytes: Conteúdo binário do arquivo
            mime_type: Tipo MIME do arquivo (application/pdf, image/jpeg, image/png)
            document_type: Tipo de documento (default: "invoice")

        Returns:
            Dict contendo a análise estruturada
        """
        try:
            logger.info(
                f"Iniciando análise OpenAI de arquivo binário (mime_type: {mime_type}, tipo: {document_type})"
            )

            import base64
            
            # Encodar arquivo em base64 para enviar para OpenAI
            file_base64 = base64.standard_b64encode(file_bytes).decode("utf-8")

            # Determinar o media type para a API da OpenAI
            openai_mime_type = mime_type
            if mime_type == "application/pdf":
                # OpenAI não suporta PDF direto na versão de análise de imagem
                # Vamos converter para texto ou usar uma abordagem alternativa
                logger.warning("PDF recebido - será processado como imagem/documento")
                openai_mime_type = "image/png"  # Fallback (idealmente já teria OCR)
            
            # Preparar mensagem com conteúdo codificado
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": self.EXTRACTION_PROMPT.replace("{document_content}", "[IMAGE/DOCUMENT CONTENT]")},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{openai_mime_type};base64,{file_base64}",
                                    "detail": "high",  # High detail for financial accuracy
                                }
                            }
                        ]
                    }
                ],
                temperature=0.0,
                timeout=60,
            )

            response_text = response.choices[0].message.content.strip()

            # Remover markdown code blocks se existirem
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]

            response_text = response_text.strip()

            # Parse JSON
            analysis_result = json.loads(response_text)

            # Validar estrutura
            self._validate_analysis_structure(analysis_result)

            return {
                "status": "success",
                "timestamp": datetime.utcnow().isoformat(),
                "analysis": analysis_result,
                "model": self.model,
                "file_type": mime_type,
                "document_type": document_type,
            }

        except json.JSONDecodeError as e:
            logger.error(f"Erro ao fazer parse do JSON da resposta: {e}")
            raise ValueError(
                "OpenAI retornou uma resposta inválida. Tente novamente."
            )
        except Exception as e:
            logger.error(f"Erro durante análise de arquivo: {e}")
            raise

    def _validate_analysis_structure(self, analysis: Dict[str, Any]) -> None:
        """
        Valida se a análise retornada possui a estrutura esperada.

        Args:
            analysis: Dicionário com a análise

        Raises:
            ValueError: Se a estrutura for inválida
        """
        # Campos críticos obrigatórios
        required_fields = ["document_type", "supplier", "financial_summary", "items", "compliance"]

        for field in required_fields:
            if field not in analysis:
                raise ValueError(f"Campo obrigatório ausente: {field}")

        # Validar tipos dos campos estruturados
        if not isinstance(analysis.get("supplier"), dict):
            raise ValueError("'supplier' deve ser um objeto")

        if not isinstance(analysis.get("financial_summary"), dict):
            raise ValueError("'financial_summary' deve ser um objeto")

        if not isinstance(analysis.get("compliance"), dict):
            raise ValueError("'compliance' deve ser um objeto")

        if not isinstance(analysis.get("items", []), list):
            raise ValueError("'items' deve ser uma lista")

        # Validar compliance tem os campos esperados
        compliance = analysis["compliance"]
        if not isinstance(compliance.get("potential_fraud_flags", []), list):
            raise ValueError("'compliance.potential_fraud_flags' deve ser uma lista")

        if not isinstance(compliance.get("recommendations", []), list):
            raise ValueError("'compliance.recommendations' deve ser uma lista")

        logger.info(f"✅ Análise validada com sucesso: {analysis.get('document_type')}")
