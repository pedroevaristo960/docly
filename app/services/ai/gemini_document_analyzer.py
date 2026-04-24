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

    INVOICE_ANALYSIS_PROMPT = """Você é um especialista em processamento e análise de faturas.

Analise a fatura fornecida e extraia TODOS os dados de forma estruturada e precisa.

⚠️ REGRAS CRÍTICAS:
- Extraia valores NUMÉRICOS precisos (não aproximações)
- Identifique a moeda corretamente
- Confirme que subtotal + imposto - desconto = total
- Se não conseguir extrair um valor, use null
- De confiança honesta para cada campo (0.0 = pessima segurança, 1.0 = maxima seguranca)
- Detecte possíveis problemas, inconsistências ou bandeiras de fraude
- Valide se todos os campos obrigatórios estão presentes

RETORNE APENAS O JSON VÁLIDO, SEM MARKDOWN, COM ESSA ESTRUTURA EXATA:

{
  "document_type": "invoice",
  "extracted_invoice_number": "INV-2024-001234",
  "confidence_overall": 0.95,
  "supplier": {
    "name": "Nome da Empresa Fornecedora",
    "tax_id": "CNPJ/CPF",
    "email": "email@empresa.com",
    "phone": "+55 11 98765-4321",
    "address": "Rua Exemplo, 123, São Paulo, SP",
    "confidence": 0.95
  },
  "dates": {
    "issue_date": "2024-04-20",
    "due_date": "2024-05-20",
    "payment_terms": "30 dias",
    "confidence": 0.95
  },
  "financial_summary": {
    "currency": "BRL",
    "subtotal": 1000.00,
    "tax_amount": 150.00,
    "discount_amount": 0.00,
    "total": 1150.00,
    "tax_rate": 0.15,
    "confidence": 0.98
  },
  "items": [
    {
      "description": "Serviço de Consultoria - Horas: 40",
      "quantity": 40,
      "unit_price": 25.00,
      "total": 1000.00,
      "category": "Serviços Profissionais",
      "tax_rate": 0.15,
      "confidence": 0.95
    }
  ],
  "quality_assessment": {
    "overall_score": 92,
    "completeness": 95,
    "consistency": 90,
    "format_compliance": 90,
    "issues": [
      "Campo endereço do cliente ausente",
      "Banco não especificado"
    ]
  },
  "compliance": {
    "has_required_fields": true,
    "potential_fraud_flags": [],
    "missing_information": ["endereco_cliente", "dados_bancarios"],
    "suspicious_patterns": [],
    "recommendations": [
      "Verificar se imposto foi calculado corretamente",
      "Pedir referência bancária do fornecedor",
      "Confirmar que o total está correto"
    ]
  },
  "raw_text": "TEXTO COMPLETO EXTRAÍDO DA FATURA...",
  "document_summary": "Fatura emitida pela [Empresa] em [Data] referente a [Descrição dos serviços] no valor de [Total].",
  "processing_notes": "Fatura em ótimo estado, OCR perfeito, todos os dados extraídos com sucesso.",
  "ocr_quality": 0.98
}

IMPORTANTE:
- Todos os ids são opcionais (será preenchidos pelo sistema)
- confidence_overall = mediana das confidences dos campos principais
- Se um campo não existir no documento, deixe null (não omita)
- Items é uma lista - cada item é uma linha da tabela
- Sempre valide: subtotal + tax_amount - discount_amount = total"""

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
        Valida se a análise retornada possui a estrutura esperada para fatura.

        Args:
            analysis: Dicionário com a análise

        Raises:
            ValueError: Se a estrutura for inválida
        """
        required_fields = [
            "document_type",
            "extracted_invoice_number",
            "confidence_overall",
            "supplier",
            "dates",
            "financial_summary",
            "items",
            "quality_assessment",
            "compliance",
            "raw_text",
            "document_summary",
        ]

        # Validar campos principais
        for field in required_fields:
            if field not in analysis:
                raise ValueError(f"Campo obrigatório ausente: {field}")

        # Validar estruturas aninhadas
        if not isinstance(analysis["supplier"], dict):
            raise ValueError("Campo 'supplier' deve ser um objeto")

        if not isinstance(analysis["dates"], dict):
            raise ValueError("Campo 'dates' deve ser um objeto")

        if not isinstance(analysis["financial_summary"], dict):
            raise ValueError("Campo 'financial_summary' deve ser um objeto")

        if not isinstance(analysis["items"], list):
            raise ValueError("Campo 'items' deve ser uma lista")

        if not isinstance(analysis["quality_assessment"], dict):
            raise ValueError("Campo 'quality_assessment' deve ser um objeto")

        if not isinstance(analysis["compliance"], dict):
            raise ValueError("Campo 'compliance' deve ser um objeto")

        # Validar confiança (0-1)
        if not (0 <= analysis.get("confidence_overall", 0) <= 1):
            raise ValueError("confidence_overall deve estar entre 0 e 1")

        # Validar financial_summary
        financial = analysis["financial_summary"]
        if not all(k in financial for k in ["currency", "subtotal", "total", "confidence"]):
            raise ValueError("financial_summary faltam campos obrigatórios")

        # Validar items não está vazia
        if len(analysis["items"]) == 0:
            raise ValueError("items não pode estar vazia")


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
