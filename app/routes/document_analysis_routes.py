import logging
import base64
from typing import Optional

from fastapi import APIRouter, HTTPException, UploadFile, File, Form

from app.services.ai.gemini_document_analyzer import GeminiDocumentAnalyzer
from app.schemas.document_analysis_schema import (
    DocumentAnalysisRequest,
    DocumentAnalysisResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/analysis",
    tags=["Document Analysis"],
)


@router.post("/analyze/text", response_model=DocumentAnalysisResponse)
async def analyze_text(request: DocumentAnalysisRequest):
    """
    Analisa um documento de texto fornecido como string.
    Formato profissional estruturado para faturas/documentos.

    **Parâmetros:**
    - `texto` (str): Conteúdo completo do documento a ser analisado
    - `document_type` (str): Tipo de documento (default: "invoice")

    **Retorna:**
    Análise estruturada com:
    - Dados do fornecedor
    - Datas (emissão e vencimento)
    - Resumo financeiro (subtotal, impostos, desconto, total)
    - Itens detalhados
    - Avaliação de qualidade
    - Verificações de conformidade e fraude
    - Recomendações de ação
    """
    try:
        if not request.texto:
            raise HTTPException(
                status_code=400, detail="Campo 'texto' é obrigatório"
            )

        analyzer = GeminiDocumentAnalyzer()
        result = await analyzer.analyze_text(
            request.texto, 
            document_type=request.document_type or "invoice"
        )

        return DocumentAnalysisResponse(**result)

    except ValueError as e:
        logger.error(f"Erro na análise de texto: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Erro inesperado: {e}")
        raise HTTPException(
            status_code=500, detail="Erro ao processar a análise do documento"
        )


@router.post("/analyze/file", response_model=DocumentAnalysisResponse)
async def analyze_file(
    file: UploadFile = File(...),
    document_type: str = "invoice",
):
    """
    Analisa um documento enviado como arquivo (PDF ou imagem).
    Formato profissional estruturado para faturas/documentos.

    **Parâmetros:**
    - `file` (UploadFile): Arquivo PDF ou imagem (JPG, PNG)
    - `document_type` (str): Tipo de documento (default: "invoice")

    **Retorna:**
    Análise profissional estruturada com:
    - Dados do fornecedor
    - Datas (emissão e vencimento)
    - Resumo financeiro
    - Itens da fatura
    - Avaliação de qualidade
    - Verificações de conformidade
    - Recomendações
    """
    try:
        # Determinar MIME type
        content_type = file.content_type or "application/pdf"

        if content_type not in [
            "application/pdf",
            "image/jpeg",
            "image/png",
            "image/webp",
        ]:
            raise HTTPException(
                status_code=400,
                detail="Formato não suportado. Use PDF, JPG, PNG ou WebP",
            )

        # Ler bytes do arquivo
        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(status_code=400, detail="Arquivo vazio")

        analyzer = GeminiDocumentAnalyzer()
        result = await analyzer.analyze_file(
            file_bytes, 
            mime_type=content_type,
            document_type=document_type
        )

        return DocumentAnalysisResponse(**result)

    except HTTPException as e:
        raise e
    except ValueError as e:
        logger.error(f"Erro na análise de arquivo: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Erro inesperado ao processar arquivo: {e}")
        raise HTTPException(
            status_code=500, detail="Erro ao processar a análise do documento"
        )


@router.post("/analyze/base64", response_model=DocumentAnalysisResponse)
async def analyze_base64(
    file_data: str = Form(...),
    mime_type: str = Form("application/pdf"),
    document_type: str = Form("invoice"),
):
    """
    Analisa um documento enviado como Base64.
    Formato profissional estruturado para faturas/documentos.

    **Parâmetros:**
    - `file_data` (str): Conteúdo do arquivo em Base64
    - `mime_type` (str): Tipo MIME do arquivo (padrão: application/pdf)
    - `document_type` (str): Tipo de documento (padrão: invoice)

    **Retorna:**
    Análise profissional estruturada
    """
    try:
        if mime_type not in [
            "application/pdf",
            "image/jpeg",
            "image/png",
            "image/webp",
        ]:
            raise HTTPException(
                status_code=400,
                detail="Formato não suportado. Use PDF, JPG, PNG ou WebP",
            )

        # Decodificar Base64
        try:
            file_bytes = base64.b64decode(file_data)
        except Exception as e:
            raise HTTPException(
                status_code=400, detail="Base64 inválido"
            )

        if not file_bytes:
            raise HTTPException(status_code=400, detail="Arquivo vazio")

        analyzer = GeminiDocumentAnalyzer()
        result = await analyzer.analyze_file(
            file_bytes, 
            mime_type=mime_type,
            document_type=document_type
        )

        return DocumentAnalysisResponse(**result)

    except HTTPException as e:
        raise e
    except ValueError as e:
        logger.error(f"Erro na análise Base64: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Erro inesperado ao processar Base64: {e}")
        raise HTTPException(
            status_code=500, detail="Erro ao processar a análise do documento"
        )


@router.get("/health", tags=["Health"])
async def health():
    """
    Verifica se o serviço de análise Gemini está disponível.
    """
    try:
        analyzer = GeminiDocumentAnalyzer()
        return {
            "status": "ok",
            "service": "gemini-document-analyzer",
            "version": "1.0.0",
        }
    except Exception as e:
        logger.error(f"Serviço indisponível: {e}")
        raise HTTPException(status_code=503, detail="Serviço de análise indisponível")
