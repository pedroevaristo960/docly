from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.invoice_item_service import InvoiceItemService
from app.schemas.invoice_item_schema import InvoiceItemCreate, InvoiceItemUpdate, InvoiceItemResponse
from app.core.errors import NotFoundError

router = APIRouter(tags=["Invoice Items"])
service = InvoiceItemService()

@router.post("/invoice-items", response_model=InvoiceItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(data: InvoiceItemCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.create(db, data)

@router.get("/invoice-items/{item_id}", response_model=InvoiceItemResponse)
async def get_item(item_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return await service.get_by_id(db, item_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/invoice-items", response_model=List[InvoiceItemResponse])
async def get_items(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.get_all(db)

@router.put("/invoice-items/{item_id}", response_model=InvoiceItemResponse)
async def update_item(item_id: int, data: InvoiceItemUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return await service.update_by_id(db, item_id, data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.delete("/invoice-items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        await service.delete_by_id(db, item_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))