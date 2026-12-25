from fastapi import APIRouter, status

from app.core.errors import BadRequestError
from app.core.permissions import company_for_create, company_scope
from app.routes.common import DB, CurrentUser, Page, page_response
from app.schemas.invoice_item_schema import InvoiceItemResponse
from app.schemas.invoice_schema import InvoiceCreate, InvoiceResponse, InvoiceUpdate
from app.schemas.standard_responses import CreatedResponse, DeletedResponse, OperationResponse, UpdatedResponse
from app.schemas.types import InvoiceStatusName, UtcDateTime
from app.services.document_service import DocumentService
from app.services.invoice_item_service import InvoiceItemService
from app.services.invoice_service import InvoiceService

router = APIRouter(prefix="/invoices", tags=["Invoices"])
service = InvoiceService()
documents = DocumentService()
items = InvoiceItemService()


@router.post("", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_invoice(data: InvoiceCreate, db: DB, current_user: CurrentUser):
    document = await documents.get_for_user(db, data.document_id, current_user)
    data.company_id = company_for_create(current_user, data.company_id or document.company_id)
    if data.company_id != document.company_id:
        raise BadRequestError("O documento pertence a outra empresa")
    invoice = await service.create(db, data)
    return CreatedResponse(message="Fatura criada com sucesso", data=InvoiceResponse.model_validate(invoice))


@router.get("", response_model=OperationResponse)
async def get_invoices(
    db: DB,
    current_user: CurrentUser,
    params: Page,
    company_id: int | None = None,
    status: InvoiceStatusName | None = None,
    date_from: UtcDateTime | None = None,
    date_to: UtcDateTime | None = None,
    min_total: float | None = None,
    max_total: float | None = None,
):
    """As datas filtram pela data de emissão."""
    conditions = service.build_filters(
        company_id=company_scope(current_user, company_id),
        status=status,
        date_from=date_from,
        date_to=date_to,
        min_total=min_total,
        max_total=max_total,
    )
    result = await service.get_page(db, *conditions, page=params.page, limit=params.limit)
    return page_response("Faturas listadas com sucesso", InvoiceResponse, result, params)


@router.get("/{invoice_id}", response_model=OperationResponse)
async def get_invoice(invoice_id: int, db: DB, current_user: CurrentUser):
    invoice = await service.get_for_user(db, invoice_id, current_user)
    return OperationResponse(message="Fatura obtida com sucesso", data=InvoiceResponse.model_validate(invoice))


@router.get("/{invoice_id}/items", response_model=OperationResponse)
async def get_invoice_items(invoice_id: int, db: DB, current_user: CurrentUser, params: Page):
    await service.get_for_user(db, invoice_id, current_user)
    result = await items.get_page(
        db, *items.build_filters(invoice_id=invoice_id), page=params.page, limit=params.limit
    )
    return page_response("Itens listados com sucesso", InvoiceItemResponse, result, params)


@router.put("/{invoice_id}", response_model=UpdatedResponse)
async def update_invoice(invoice_id: int, data: InvoiceUpdate, db: DB, current_user: CurrentUser):
    invoice = await service.get_for_user(db, invoice_id, current_user)
    invoice = await service.update(db, invoice, data)
    return UpdatedResponse(message="Fatura atualizada com sucesso", data=InvoiceResponse.model_validate(invoice))


@router.delete("/{invoice_id}", response_model=DeletedResponse)
async def delete_invoice(invoice_id: int, db: DB, current_user: CurrentUser):
    await service.delete(db, await service.get_for_user(db, invoice_id, current_user))
    return DeletedResponse(message="Fatura apagada com sucesso", deleted_id=invoice_id, resource_type="invoice")
