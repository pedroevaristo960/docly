from fastapi import APIRouter, status

from app.core.permissions import company_scope
from app.routes.common import DB, CurrentUser, Page, page_response
from app.schemas.ai_extraction_schema import (
    AIExtractionCreate,
    AIExtractionResponse,
    AIExtractionUpdate,
    ProcessDocumentRequest,
)
from app.schemas.standard_responses import CreatedResponse, DeletedResponse, OperationResponse, UpdatedResponse
from app.services.ai.ai_extraction_service import AIExtractionPipeline
from app.services.ai_extraction_service import AIExtractionService
from app.services.document_service import DocumentService

router = APIRouter(prefix="/ai-extractions", tags=["AI Extractions"])
service = AIExtractionService()
documents = DocumentService()


@router.post("", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_extraction(data: AIExtractionCreate, db: DB, current_user: CurrentUser):
    await documents.get_for_user(db, data.document_id, current_user)
    obj = await service.create(db, data)
    return CreatedResponse(message="Extração IA criada com sucesso", data=AIExtractionResponse.model_validate(obj))


@router.post("/process", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def process_and_create_extraction(request: ProcessDocumentRequest, db: DB, current_user: CurrentUser):
    """
    Extrai dados de texto (OCR) ou de uma imagem por URL e guarda a extração, sem criar fatura.
    Para um ficheiro carregado na API usa `POST /documents/{id}/process`.
    """
    await documents.get_for_user(db, request.document_id, current_user)
    result = await AIExtractionPipeline().process_document(
        ocr_text=request.ocr_text,
        doc_type=request.doc_type,
        model_type=request.model_type,
        image_url=request.image_url,
    )
    obj = await service.create(
        db,
        AIExtractionCreate(
            document_id=request.document_id,
            raw_text=request.ocr_text,
            structured_json=result["structured_json"],
            model_used=result["model_used"],
            tokens_used=result["tokens_used"],
            confidence=result["confidence"],
        ),
    )
    return CreatedResponse(
        message="Documento processado e extração IA criada com sucesso",
        data=AIExtractionResponse.model_validate(obj),
    )


@router.get("", response_model=OperationResponse)
async def get_extractions(
    db: DB,
    current_user: CurrentUser,
    params: Page,
    company_id: int | None = None,
    document_id: int | None = None,
):
    """Superadmin vê tudo; os restantes apenas o que é da sua empresa."""
    conditions = service.build_filters(
        company_id=company_scope(current_user, company_id), document_id=document_id
    )
    result = await service.get_page(db, *conditions, page=params.page, limit=params.limit)
    return page_response("Extrações listadas com sucesso", AIExtractionResponse, result, params)


@router.get("/{extraction_id}", response_model=OperationResponse)
async def get_extraction(extraction_id: int, db: DB, current_user: CurrentUser):
    obj = await service.get_for_user(db, extraction_id, current_user)
    return OperationResponse(message="Extração IA obtida com sucesso", data=AIExtractionResponse.model_validate(obj))


@router.put("/{extraction_id}", response_model=UpdatedResponse)
async def update_extraction(extraction_id: int, data: AIExtractionUpdate, db: DB, current_user: CurrentUser):
    obj = await service.get_for_user(db, extraction_id, current_user)
    obj = await service.update(db, obj, data)
    return UpdatedResponse(message="Extração IA atualizada com sucesso", data=AIExtractionResponse.model_validate(obj))


@router.delete("/{extraction_id}", response_model=DeletedResponse)
async def delete_extraction(extraction_id: int, db: DB, current_user: CurrentUser):
    await service.delete(db, await service.get_for_user(db, extraction_id, current_user))
    return DeletedResponse(
        message="Extração IA apagada com sucesso", deleted_id=extraction_id, resource_type="ai_extraction"
    )
