from fastapi import APIRouter, status

from app.core.permissions import company_scope
from app.routes.common import DB, CurrentUser, Page, page_response
from app.schemas.ocr_job_schema import OCRJobCreate, OCRJobResponse, OCRJobUpdate
from app.schemas.standard_responses import CreatedResponse, DeletedResponse, OperationResponse, UpdatedResponse
from app.services.document_service import DocumentService
from app.services.ocr_job_service import OCRJobService

router = APIRouter(prefix="/ocr-jobs", tags=["OCR Jobs"])
service = OCRJobService()
documents = DocumentService()


@router.post("", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_ocr_job(data: OCRJobCreate, db: DB, current_user: CurrentUser):
    await documents.get_for_user(db, data.document_id, current_user)
    obj = await service.create(db, data)
    return CreatedResponse(message="Tarefa de OCR criada com sucesso", data=OCRJobResponse.model_validate(obj))


@router.get("", response_model=OperationResponse)
async def get_ocr_jobs(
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
    return page_response("Tarefas listadas com sucesso", OCRJobResponse, result, params)


@router.get("/{job_id}", response_model=OperationResponse)
async def get_ocr_job(job_id: int, db: DB, current_user: CurrentUser):
    obj = await service.get_for_user(db, job_id, current_user)
    return OperationResponse(message="Tarefa de OCR obtida com sucesso", data=OCRJobResponse.model_validate(obj))


@router.put("/{job_id}", response_model=UpdatedResponse)
async def update_ocr_job(job_id: int, data: OCRJobUpdate, db: DB, current_user: CurrentUser):
    obj = await service.get_for_user(db, job_id, current_user)
    obj = await service.update(db, obj, data)
    return UpdatedResponse(message="Tarefa de OCR atualizada com sucesso", data=OCRJobResponse.model_validate(obj))


@router.delete("/{job_id}", response_model=DeletedResponse)
async def delete_ocr_job(job_id: int, db: DB, current_user: CurrentUser):
    await service.delete(db, await service.get_for_user(db, job_id, current_user))
    return DeletedResponse(
        message="Tarefa de OCR apagada com sucesso", deleted_id=job_id, resource_type="ocr_job"
    )
