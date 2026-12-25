from pathlib import PurePath

from fastapi import APIRouter, File, Form, UploadFile, status
from fastapi.responses import FileResponse

from app.core import storage
from app.core.permissions import company_for_create, company_scope, is_superadmin
from app.models.document import Document
from app.routes.common import DB, CurrentUser, Page, page_response
from app.schemas.ai_extraction_schema import AIExtractionResponse
from app.schemas.document_schema import DocumentCreate, DocumentResponse, DocumentUpdate
from app.schemas.invoice_item_schema import InvoiceItemResponse
from app.schemas.invoice_schema import InvoiceResponse
from app.schemas.standard_responses import CreatedResponse, DeletedResponse, OperationResponse, UpdatedResponse
from app.schemas.types import DocumentStatus
from app.services.document_processing_service import DocumentProcessingService
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["Documents"])
service = DocumentService()
processing = DocumentProcessingService()


@router.post("/upload", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    db: DB,
    current_user: CurrentUser,
    file: UploadFile = File(..., description="PDF, JPG, PNG, WebP ou GIF"),
    company_id: int | None = Form(None, description="Só necessário para superadmin"),
):
    """Carrega o ficheiro e cria o documento. A seguir: `POST /documents/{id}/process`."""
    company_id = company_for_create(current_user, company_id)
    content, mime_type = await storage.read_upload(file)
    document = await service.upload(
        db,
        company_id=company_id,
        user_id=current_user.id,
        filename=PurePath(file.filename or "documento").name[-255:],
        content=content,
        mime_type=mime_type,
    )
    return CreatedResponse(message="Documento carregado com sucesso", data=DocumentResponse.model_validate(document))


@router.post("/{document_id}/process", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def process_document(document_id: int, db: DB, current_user: CurrentUser):
    """
    Lê o ficheiro com IA e cria a extração, a fatura e os itens.

    A fatura fica `needs_review` quando algo não bate certo; os motivos vêm em `review_reasons`.
    """
    document = await service.get_for_user(db, document_id, current_user)
    result = await processing.process(db, document)
    return CreatedResponse(
        message="Documento processado com sucesso",
        data={
            "invoice": InvoiceResponse.model_validate(result.invoice),
            "items": [InvoiceItemResponse.model_validate(item) for item in result.items],
            "extraction": AIExtractionResponse.model_validate(result.extraction),
            "review_reasons": result.review_reasons,
        },
    )


@router.get("/{document_id}/file", response_class=FileResponse)
async def download_document(document_id: int, db: DB, current_user: CurrentUser):
    """Descarrega o ficheiro original."""
    document = await service.get_for_user(db, document_id, current_user)
    path = storage.locate(document.storage_path, document.company_id)
    return FileResponse(path, filename=document.filename, headers={"X-Content-Type-Options": "nosniff"})


@router.post("", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_document(data: DocumentCreate, db: DB, current_user: CurrentUser):
    """Regista só os metadados, para ficheiros guardados fora da API. Para enviar o ficheiro usa `/upload`."""
    data.company_id = company_for_create(current_user, data.company_id)
    if not is_superadmin(current_user) or data.uploaded_by_user_id is None:
        data.uploaded_by_user_id = current_user.id
    document = await service.create(db, data)
    return CreatedResponse(message="Documento criado com sucesso", data=DocumentResponse.model_validate(document))


@router.get("", response_model=OperationResponse)
async def get_documents(
    db: DB,
    current_user: CurrentUser,
    params: Page,
    company_id: int | None = None,
    status: DocumentStatus | None = None,
):
    """Superadmin vê todos; os restantes apenas os da sua empresa."""
    scope = company_scope(current_user, company_id)
    conditions = [] if scope is None else [Document.company_id == scope]
    if status is not None:
        conditions.append(Document.status == status)
    result = await service.get_page(db, *conditions, page=params.page, limit=params.limit)
    return page_response("Documentos listados com sucesso", DocumentResponse, result, params)


@router.get("/{document_id}", response_model=OperationResponse)
async def get_document(document_id: int, db: DB, current_user: CurrentUser):
    document = await service.get_for_user(db, document_id, current_user)
    return OperationResponse(message="Documento obtido com sucesso", data=DocumentResponse.model_validate(document))


@router.put("/{document_id}", response_model=UpdatedResponse)
async def update_document(document_id: int, data: DocumentUpdate, db: DB, current_user: CurrentUser):
    document = await service.get_for_user(db, document_id, current_user)
    document = await service.update(db, document, data)
    return UpdatedResponse(
        message="Documento atualizado com sucesso", data=DocumentResponse.model_validate(document)
    )


@router.delete("/{document_id}", response_model=DeletedResponse)
async def delete_document(document_id: int, db: DB, current_user: CurrentUser):
    """Apaga o documento e o ficheiro. Devolve 409 se ainda houver uma fatura associada."""
    await service.delete(db, await service.get_for_user(db, document_id, current_user))
    return DeletedResponse(
        message="Documento apagado com sucesso", deleted_id=document_id, resource_type="document"
    )
