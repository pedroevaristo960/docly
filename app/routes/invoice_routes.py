from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.invoice_service import InvoiceService
from app.schemas.invoice_schema import InvoiceCreate, InvoiceUpdate, InvoiceResponse
from app.schemas.standard_responses import CreatedResponse, UpdatedResponse, DeletedResponse
from app.core.errors import NotFoundError
from datetime import datetime

router = APIRouter(tags=["Invoices"])
service = InvoiceService()

@router.post("/invoices", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_invoice(data: InvoiceCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        invoice = await service.create(db, data)
        return CreatedResponse(
            message="Fatura criada com sucesso",
            data=InvoiceResponse.model_validate(invoice)
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Erro ao criar fatura: {str(e)}")

@router.get("/invoices/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(invoice_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        invoice = await service.get_by_id(db, invoice_id)
        return InvoiceResponse.model_validate(invoice)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/invoices", response_model=List[InvoiceResponse])
async def get_invoices(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: int | None = Query(None),
    status: str | None = Query(None),
    date_from: datetime | None = Query(None),
    date_to: datetime | None = Query(None),
    min_total: float | None = Query(None),
    max_total: float | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=500)
):
    """
    Listar faturas com filtros avançados.
    
    Query params:
    - company_id: Filtrar por empresa
    - status: Filtrar por status (uploaded, ocr_done, ai_done, etc)
    - date_from: Data inicial (ISO format)
    - date_to: Data final (ISO format)
    - min_total: Valor mínimo
    - max_total: Valor máximo
    - page: Número da página
    - limit: Itens por página (máx 500)
    """
    filters = {
        "company_id": company_id,
        "status": status,
        "date_from": date_from,
        "date_to": date_to,
        "min_total": min_total,
        "max_total": max_total,
    }
    
    invoices = await service.get_all_with_filters(db, filters, page, limit)
    return [InvoiceResponse.model_validate(inv) for inv in invoices]

@router.put("/invoices/{invoice_id}", response_model=UpdatedResponse)
async def update_invoice(invoice_id: int, data: InvoiceUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        invoice = await service.update_by_id(db, invoice_id, data)
        return UpdatedResponse(
            message="Fatura atualizada com sucesso",
            data=InvoiceResponse.model_validate(invoice)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.delete("/invoices/{invoice_id}", response_model=DeletedResponse, status_code=status.HTTP_200_OK)
async def delete_invoice(invoice_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        await service.delete_by_id(db, invoice_id)
        return DeletedResponse(
            message="Fatura apagada com sucesso",
            deleted_id=invoice_id,
            resource_type="invoice"
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
