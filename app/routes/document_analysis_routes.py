"""Análise de documentos por IA, sem gravar nada na base de dados."""
import base64
import binascii

from fastapi import APIRouter, File, Form, UploadFile

from app.core import storage
from app.core.errors import BadRequestError
from app.routes.common import CurrentUser
from app.schemas.document_analysis_schema import DocumentAnalysisRequest, DocumentAnalysisResponse
from app.services.ai.openai_document_analyzer import OpenAIDocumentAnalyzer

router = APIRouter(prefix="/api/v1/analysis", tags=["Document Analysis (OpenAI)"])


@router.post("/analyze/text", response_model=DocumentAnalysisResponse)
async def analyze_text(request: DocumentAnalysisRequest, _: CurrentUser):
    """Analisa texto puro (ex.: resultado de OCR)."""
    if not request.texto or not request.texto.strip():
        raise BadRequestError("Campo 'texto' é obrigatório")
    return await OpenAIDocumentAnalyzer().analyze_text(request.texto, request.document_type or "invoice")


@router.post("/analyze/file", response_model=DocumentAnalysisResponse)
async def analyze_file(_: CurrentUser, file: UploadFile = File(...), document_type: str = Form("invoice")):
    """Analisa um ficheiro PDF, JPG, PNG, WebP ou GIF."""
    content, mime_type = await storage.read_upload(file)
    return await OpenAIDocumentAnalyzer().analyze_file(content, mime_type, document_type)


@router.post("/analyze/base64", response_model=DocumentAnalysisResponse)
async def analyze_base64(
    _: CurrentUser,
    file_data: str = Form(..., description="Base64, com ou sem o prefixo data:...;base64,"),
    document_type: str = Form("invoice"),
):
    """Analisa um ficheiro em Base64. O formato é detetado pelo conteúdo."""
    if file_data.startswith("data:"):
        file_data = file_data.partition(",")[2]
    try:
        content = base64.b64decode(file_data, validate=True)
    except (binascii.Error, ValueError):
        raise BadRequestError("Base64 inválido")
    return await OpenAIDocumentAnalyzer().analyze_file(content, storage.check_content(content), document_type)


@router.get("/health")
async def health():
    """Indica se a chave de IA está configurada (não contacta a OpenAI)."""
    return {"status": "ok", "service": "openai-document-analyzer", "model": OpenAIDocumentAnalyzer().model}
