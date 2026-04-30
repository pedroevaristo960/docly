"""
OpenAI Document Analyzer - High-Precision Financial Document Extraction Engine
Powered by OpenAI GPT-4.1-mini (cost-optimized) with vision support
"""
import logging
import json
import base64
from typing import Dict, Any, Optional
from datetime import datetime, timezone

from openai import AsyncOpenAI

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class OpenAIDocumentAnalyzer:
    """
    Serviço de análise de documentos financeiros usando OpenAI GPT-4.1-mini.
    Modelo optimizado para custo: ~60% mais barato que GPT-4-turbo, 
    mantendo qualidade profissional para extração financeira.
    
    Suporta:
    - Análise de texto puro (OCR)
    - Análise de imagens (JPG, PNG, WebP) via Vision
    - Análise de ficheiros em base64
    """

    # Modelo principal: gpt-4.1-mini (melhor custo-benefício)
    MODEL = "gpt-4.1-mini"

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
        """Inicializa o cliente OpenAI com a API key configurada."""
        settings = get_settings()
        api_key = settings.OPENAI_API_KEY
        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY não está configurada. "
                "Adicione OPENAI_API_KEY ao arquivo .env"
            )
        self.client = AsyncOpenAI(api_key=api_key)
        logger.info(f"OpenAI Document Analyzer inicializado (modelo: {self.MODEL})")

    def _clean_json(self, text: str) -> str:
        """Remove markdown code fences da resposta."""
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return text.strip()

    def _validate_structure(self, data: Dict[str, Any]) -> None:
        """Valida se a análise possui a estrutura mínima esperada."""
        required = ["document_type", "supplier", "financial_summary", "items", "compliance"]
        for field in required:
            if field not in data:
                raise ValueError(f"Campo obrigatório ausente na resposta da IA: {field}")

        if not isinstance(data.get("supplier"), dict):
            raise ValueError("'supplier' deve ser um objeto")
        if not isinstance(data.get("financial_summary"), dict):
            raise ValueError("'financial_summary' deve ser um objeto")
        if not isinstance(data.get("items", []), list):
            raise ValueError("'items' deve ser uma lista")
        if not isinstance(data.get("compliance"), dict):
            raise ValueError("'compliance' deve ser um objeto")

        logger.info(f"✅ Análise validada: {data.get('document_type')}")

    async def analyze_text(self, text: str, document_type: str = "invoice") -> Dict[str, Any]:
        """
        Analisa um documento de texto puro.

        Args:
            text: Conteúdo de texto do documento (ex: texto OCR)
            document_type: Tipo de documento (default: "invoice")

        Returns:
            Dict contendo a análise estruturada
        """
        try:
            logger.info(f"Iniciando análise de texto ({self.MODEL})")

            response = await self.client.chat.completions.create(
                model=self.MODEL,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": f"Analyze this {document_type} document:\n\n{text}"}
                ],
                temperature=0.0,
                max_tokens=4096,
            )

            raw = self._clean_json(response.choices[0].message.content)
            analysis = json.loads(raw)
            self._validate_structure(analysis)

            return {
                "status": "success",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "analysis": analysis,
                "model": self.MODEL,
                "document_type": document_type,
                "tokens_used": {
                    "input": response.usage.prompt_tokens if response.usage else None,
                    "output": response.usage.completion_tokens if response.usage else None,
                    "total": response.usage.total_tokens if response.usage else None,
                },
            }

        except json.JSONDecodeError as e:
            logger.error(f"Erro ao fazer parse do JSON: {e}")
            raise ValueError("OpenAI retornou resposta inválida. Tente novamente.")
        except Exception as e:
            logger.error(f"Erro durante análise de texto: {e}")
            raise

    async def analyze_file(
        self,
        file_bytes: bytes,
        mime_type: str = "image/png",
        document_type: str = "invoice",
    ) -> Dict[str, Any]:
        """
        Analisa um documento a partir de bytes (imagem).
        Usa GPT-4.1-mini com Vision para processar a imagem diretamente.

        Args:
            file_bytes: Conteúdo binário do arquivo
            mime_type: Tipo MIME (image/jpeg, image/png, image/webp)
            document_type: Tipo de documento (default: "invoice")

        Returns:
            Dict contendo a análise estruturada
        """
        try:
            logger.info(f"Iniciando análise de ficheiro ({mime_type}, {self.MODEL})")

            # Converter para base64 data URI
            file_b64 = base64.standard_b64encode(file_bytes).decode("utf-8")
            data_uri = f"data:{mime_type};base64,{file_b64}"

            response = await self.client.chat.completions.create(
                model=self.MODEL,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": f"Analyze this {document_type} document image and extract all financial data.",
                            },
                            {
                                "type": "image_url",
                                "image_url": {"url": data_uri, "detail": "high"},
                            },
                        ],
                    },
                ],
                temperature=0.0,
                max_tokens=4096,
            )

            raw = self._clean_json(response.choices[0].message.content)
            analysis = json.loads(raw)
            self._validate_structure(analysis)

            return {
                "status": "success",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "analysis": analysis,
                "model": self.MODEL,
                "file_type": mime_type,
                "document_type": document_type,
                "tokens_used": {
                    "input": response.usage.prompt_tokens if response.usage else None,
                    "output": response.usage.completion_tokens if response.usage else None,
                    "total": response.usage.total_tokens if response.usage else None,
                },
            }

        except json.JSONDecodeError as e:
            logger.error(f"Erro ao fazer parse do JSON: {e}")
            raise ValueError("OpenAI retornou resposta inválida. Tente novamente.")
        except Exception as e:
            logger.error(f"Erro durante análise de ficheiro: {e}")
            raise
