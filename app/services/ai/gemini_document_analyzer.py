import logging
import json
from typing import Dict, Any, Optional
from datetime import datetime

import google.generativeai as genai

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class GeminiDocumentAnalyzer:
    """
    Serviço profissional de análise de documentos/faturas usando Gemini 1.5 Pro.
    Extrai dados estruturados compatíveis com modelos de banco de dados.
    """

    INVOICE_ANALYSIS_PROMPT = """You are a deterministic financial document analyzer specialized in invoices, receipts, and billing statements.

🎯 OBJECTIVE: Extract structured, verifiable data. Return ONLY valid JSON.

⚠️ MANDATORY RULES (STRICT COMPLIANCE):

1. DO NOT HALLUCINATE
   - Unknown field? Return null
   - Never infer without evidence

2. NUMERICAL ACCURACY
   - Validate: subtotal + tax_amount - discount = total
   - If mismatch → Keep values + flag in recommendations

3. CONFIDENCE SCORING (0.0 to 1.0)
   - Assign per critical field: supplier.name, supplier.tax_id, total
   - Lower score if OCR noise/ambiguity detected

4. DATE FORMAT: ISO 8601 (YYYY-MM-DD) or null

5. CURRENCY DETECTION
   - Explicit detection only (USD, EUR, BRL, AOA, etc.)
   - No assumptions

6. OUTPUT FORMAT: STRICTLY JSON, NO MARKDOWN, NO TEXT OUTSIDE JSON

🧾 EXACT SCHEMA (REQUIRED):

{
  "document_type": "invoice | receipt | unknown",
  "supplier": {
    "name": "string or null",
    "tax_id": "string or null",
    "confidence": 0.0 to 1.0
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

🔍 EXTRACTION LOGIC:
- Identify supplier from header/logo/tax identifier
- Extract line items; empty array if none exist
- Normalize OCR: Replace 'O'→'0' in numeric context, remove currency symbols from numbers

🚨 FRAUD FLAGS (ADD IF):
- Total ≠ calculated sum
- Missing tax_id
- Negative totals
- Duplicate line items
- Impossible values

📥 DOCUMENT TO ANALYZE:

"""

    def __init__(self):
        """Inicializa o cliente Gemini com a API key configurada."""
        settings = get_settings()
        if not settings.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY não está configurada. "
                "Adicione GEMINI_API_KEY ao arquivo .env"
            )
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel("gemini-2.0-flash")
        logger.info("Gemini Document Analyzer inicializado com sucesso")

    async def analyze_text(self, text: str, document_type: str = "invoice") -> Dict[str, Any]:
        """
        Analisa um documento de texto puro (profissional/fatura).

        Args:
            text: Conteúdo de texto do documento
            document_type: Tipo de documento (default: "invoice")

        Returns:
            Dict contendo a análise estruturada
        """
        try:
            logger.info(f"Iniciando análise profissional de {document_type}")

            full_prompt = f"{self.INVOICE_ANALYSIS_PROMPT}\n\n{text}"

            response = self.model.generate_content(full_prompt)

            # Extrair o texto da resposta
            response_text = response.text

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
                "model": "gemini-2.0-flash",
            }

        except json.JSONDecodeError as e:
            logger.error(f"Erro ao fazer parse do JSON da resposta: {e}")
            raise ValueError(
                "Gemini retornou uma resposta inválida. Tente novamente."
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
                f"Iniciando análise profissional de arquivo binário (mime_type: {mime_type}, tipo: {document_type})"
            )

            # Preparar conteúdo com arquivo e prompt
            response = self.model.generate_content(
                [
                    self.INVOICE_ANALYSIS_PROMPT,
                    {
                        "mime_type": mime_type,
                        "data": file_bytes,
                    },
                ]
            )

            # Extrair o texto da resposta
            response_text = response.text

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
                "model": "gemini-2.0-flash",
                "file_type": mime_type,
            }

        except json.JSONDecodeError as e:
            logger.error(f"Erro ao fazer parse do JSON da resposta: {e}")
            raise ValueError(
                "Gemini retornou uma resposta inválida. Tente novamente."
            )
        except Exception as e:
            logger.error(f"Erro durante análise de arquivo: {e}")
            raise

    def _validate_analysis_structure(self, analysis: Dict[str, Any]) -> None:
        """
        Valida se a análise retornada possui a estrutura esperada.
        Suporta formato simplificado conforme spec do usuário.

        Args:
            analysis: Dicionário com a análise

        Raises:
            ValueError: Se a estrutura for inválida
        """
        # Campos críticos obrigatórios (nova especificação simplificada)
        required_fields = ["document_type", "supplier", "financial_summary", "compliance"]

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

        # Validar supplier tem os campos mínimos
        supplier = analysis["supplier"]
        if "confidence" not in supplier:
            raise ValueError("'supplier.confidence' é obrigatório")

        if not (0 <= supplier.get("confidence", 0) <= 1):
            raise ValueError("'supplier.confidence' deve estar entre 0 e 1")

        # Validar compliance tem os campos esperados
        compliance = analysis["compliance"]
        if not isinstance(compliance.get("potential_fraud_flags", []), list):
            raise ValueError("'compliance.potential_fraud_flags' deve ser uma lista")

        if not isinstance(compliance.get("recommendations", []), list):
            raise ValueError("'compliance.recommendations' deve ser uma lista")

        logger.info(f"✅ Análise validada com sucesso: {analysis.get('document_type')}")


# Função auxiliar para compatibilidade com o padrão existente
async def call_gemini(prompt: str, file_bytes: bytes = None) -> str:
    """
    Função auxiliar que implementa o padrão fornecido pelo usuário.
    Compatível com código legado.

    Args:
        prompt: Prompt customizado
        file_bytes: Bytes do arquivo (opcional)

    Returns:
        Texto da resposta do Gemini
    """
    settings = get_settings()
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY não está configurada")

    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-2.0-flash")

    if file_bytes:
        response = model.generate_content(
            [
                prompt,
                {
                    "mime_type": "application/pdf",
                    "data": file_bytes,
                },
            ]
        )
    else:
        response = model.generate_content(prompt)

    return response.text
