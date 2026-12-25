from fastapi import APIRouter, status

from app.core.permissions import company_scope
from app.routes.common import DB, CurrentUser, Page, page_response
from app.schemas.invoice_item_schema import InvoiceItemCreate, InvoiceItemResponse, InvoiceItemUpdate
from app.schemas.standard_responses import CreatedResponse, DeletedResponse, OperationResponse, UpdatedResponse
from app.services.invoice_item_service import InvoiceItemService
from app.services.invoice_service import InvoiceService

router = APIRouter(prefix="/invoice-items", tags=["Invoice Items"])
service = InvoiceItemService()
invoices = InvoiceService()


@router.post("", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_item(data: InvoiceItemCreate, db: DB, current_user: CurrentUser):
    await invoices.get_for_user(db, data.invoice_id, current_user)
    obj = await service.create(db, data)
    return CreatedResponse(message="Item de fatura criado com sucesso", data=InvoiceItemResponse.model_validate(obj))


@router.get("", response_model=OperationResponse)
async def get_items(
    db: DB,
    current_user: CurrentUser,
    params: Page,
    company_id: int | None = None,
    invoice_id: int | None = None,
):
    """Superadmin vê tudo; os restantes apenas o que é da sua empresa."""
    conditions = service.build_filters(
        company_id=company_scope(current_user, company_id), invoice_id=invoice_id
    )
    result = await service.get_page(db, *conditions, page=params.page, limit=params.limit)
    return page_response("Itens listados com sucesso", InvoiceItemResponse, result, params)


@router.get("/{item_id}", response_model=OperationResponse)
async def get_item(item_id: int, db: DB, current_user: CurrentUser):
    obj = await service.get_for_user(db, item_id, current_user)
    return OperationResponse(message="Item de fatura obtido com sucesso", data=InvoiceItemResponse.model_validate(obj))


@router.put("/{item_id}", response_model=UpdatedResponse)
async def update_item(item_id: int, data: InvoiceItemUpdate, db: DB, current_user: CurrentUser):
    obj = await service.get_for_user(db, item_id, current_user)
    obj = await service.update(db, obj, data)
    return UpdatedResponse(message="Item de fatura atualizado com sucesso", data=InvoiceItemResponse.model_validate(obj))


@router.delete("/{item_id}", response_model=DeletedResponse)
async def delete_item(item_id: int, db: DB, current_user: CurrentUser):
    await service.delete(db, await service.get_for_user(db, item_id, current_user))
    return DeletedResponse(
        message="Item de fatura apagado com sucesso", deleted_id=item_id, resource_type="invoice_item"
    )
