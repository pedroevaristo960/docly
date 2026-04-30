from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.invoice_item_service import InvoiceItemService
from app.schemas.invoice_item_schema import InvoiceItemCreate, InvoiceItemUpdate, InvoiceItemResponse
from app.schemas.standard_responses import CreatedResponse, UpdatedResponse, DeletedResponse, OperationResponse
from app.core.errors import NotFoundError

router = APIRouter(tags=["Invoice Items"])
service = InvoiceItemService()

@router.post("/invoice-items", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_item(data: InvoiceItemCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        item = await service.create(db, data)
        return CreatedResponse(
            message="Item de fatura criado com sucesso",
            data=InvoiceItemResponse.model_validate(item)
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Erro ao criar item: {str(e)}")

@router.get("/invoice-items/{item_id}", response_model=OperationResponse)
async def get_item(item_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        item = await service.get_by_id(db, item_id)
        # Tenancy check via parent Invoice (fetch invoice to check company_id)
        from app.services.invoice_service import InvoiceService
        inv_service = InvoiceService()
        invoice = await inv_service.get_by_id(db, item.invoice_id)
        
        if current_user.role != "superadmin" and invoice.company_id != current_user.company_id:
            raise HTTPException(status_code=403, detail="Não tens permissão para aceder a este item")
            
        return OperationResponse(
            message="Item de fatura obtido com sucesso",
            data=InvoiceItemResponse.model_validate(item)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/invoice-items", response_model=OperationResponse)
async def get_items(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Apenas superadmin pode listar todos os itens globalmente."""
    if current_user.role != "superadmin":
         raise HTTPException(status_code=403, detail="Utilize a rota de faturas para ver itens da sua empresa")
         
    items = await service.get_all(db)
    return OperationResponse(
        message="Itens listados com sucesso",
        data=[InvoiceItemResponse.model_validate(i) for i in items]
    )

@router.put("/invoice-items/{item_id}", response_model=UpdatedResponse)
async def update_item(item_id: int, data: InvoiceItemUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        item = await service.update_by_id(db, item_id, data)
        return UpdatedResponse(
            message="Item de fatura atualizado com sucesso",
            data=InvoiceItemResponse.model_validate(item)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.delete("/invoice-items/{item_id}", response_model=DeletedResponse, status_code=status.HTTP_200_OK)
async def delete_item(item_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        await service.delete_by_id(db, item_id)
        return DeletedResponse(
            message="Item de fatura apagado com sucesso",
            deleted_id=item_id,
            resource_type="invoice_item"
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))