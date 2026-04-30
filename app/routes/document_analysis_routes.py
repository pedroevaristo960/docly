"""
Rotas de Análise de Documentos via OpenAI GPT-4.1-mini.
Suporta: texto, upload de ficheiro, e base64.
"""
import logging
import base64

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.ai.openai_document_analyzer import OpenAIDocumentAnalyzer
from app.schemas.document_analysis_schema import (
    DocumentAnalysisRequest,
    DocumentAnalysisResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/analysis",
    tags=["Document Analysis (OpenAI)"],
)

# Formatos de imagem suportados pelo GPT-4.1-mini Vision
SUPPORTED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


def _get_analyzer() -> OpenAIDocumentAnalyzer:
    """Factory que cria o analyzer e trata erros de configuração."""
    try:
        return OpenAIDocumentAnalyzer()
    except ValueError as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.post("/analyze/text", response_model=DocumentAnalysisResponse)
async def analyze_text(
    request: DocumentAnalysisRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Analisa um documento a partir de texto puro (ex: OCR extraído).

    **Body (JSON):**
    ```json
    {
      "texto": "FATURA Nº 12345\\nFornecedor: Acme Corp...",
      "document_type": "invoice"
    }
    ```
    """
    if not request.texto:
        raise HTTPException(status_code=400, detail="Campo 'texto' é obrigatório")

    analyzer = _get_analyzer()

    try:
        result = await analyzer.analyze_text(
            request.texto,
            document_type=request.document_type or "invoice",
        )
        return DocumentAnalysisResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Erro na análise de texto: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao processar documento: {str(e)}")


@router.post("/analyze/file", response_model=DocumentAnalysisResponse)
async def analyze_file(
    file: UploadFile = File(...),
    document_type: str = "invoice",
    current_user: User = Depends(get_current_user),
):
    """
    Analisa um documento enviado como ficheiro (imagem).
    Usa GPT-4.1-mini Vision para leitura direta da imagem.

    **Formatos suportados:** JPG, PNG, WebP, GIF
    
    **Exemplo (cURL):**
    ```bash
    curl -X POST /api/v1/analysis/analyze/file \\
      -H "Authorization: Bearer TOKEN" \\
      -F "file=@fatura.png" \\
      -F "document_type=invoice"
    ```
    """
    content_type = file.content_type or "image/png"

    if content_type not in SUPPORTED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Formato '{content_type}' não suportado. Use: {', '.join(SUPPORTED_IMAGE_TYPES)}",
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Ficheiro vazio")

    analyzer = _get_analyzer()

    try:
        result = await analyzer.analyze_file(
            file_bytes,
            mime_type=content_type,
            document_type=document_type,
        )
        return DocumentAnalysisResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Erro na análise de ficheiro: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao processar ficheiro: {str(e)}")


@router.post("/analyze/base64", response_model=DocumentAnalysisResponse)
async def analyze_base64(
    file_data: str = Form(...),
    mime_type: str = Form("image/png"),
    document_type: str = Form("invoice"),
    current_user: User = Depends(get_current_user),
):
    """
    Analisa um documento enviado como Base64.
    Útil para integrações frontend que convertem imagens para base64.

    **Formatos suportados:** JPG, PNG, WebP, GIF
    """
    if mime_type not in SUPPORTED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Formato '{mime_type}' não suportado. Use: {', '.join(SUPPORTED_IMAGE_TYPES)}",
        )

    try:
        file_bytes = base64.b64decode(file_data)
    except Exception:
        raise HTTPException(status_code=400, detail="Base64 inválido")

    if not file_bytes:
        raise HTTPException(status_code=400, detail="Ficheiro vazio")

    analyzer = _get_analyzer()

    try:
        result = await analyzer.analyze_file(
            file_bytes,
            mime_type=mime_type,
            document_type=document_type,
        )
        return DocumentAnalysisResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Erro na análise base64: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao processar base64: {str(e)}")


@router.get("/health")
async def health():
    """Verifica se o serviço de análise OpenAI está operacional."""
    try:
        _get_analyzer()
        return {
            "status": "ok",
            "service": "openai-document-analyzer",
            "model": OpenAIDocumentAnalyzer.MODEL,
        }
    except HTTPException as e:
        raise e
