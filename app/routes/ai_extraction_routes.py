from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.ai_extraction_service import AIExtractionService
from app.schemas.ai_extraction_schema import AIExtractionCreate, AIExtractionUpdate, AIExtractionResponse
from app.core.errors import NotFoundError

router = APIRouter(tags=["AI Extractions"])
service = AIExtractionService()

@router.post("/ai-extractions", response_model=AIExtractionResponse, status_code=status.HTTP_201_CREATED)
async def create_extraction(data: AIExtractionCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.create(db, data)

@router.get("/ai-extractions/{extraction_id}", response_model=AIExtractionResponse)
async def get_extraction(extraction_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return await service.get_by_id(db, extraction_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/ai-extractions", response_model=List[AIExtractionResponse])
async def get_extractions(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.get_all(db)

@router.put("/ai-extractions/{extraction_id}", response_model=AIExtractionResponse)
async def update_extraction(extraction_id: int, data: AIExtractionUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return await service.update_by_id(db, extraction_id, data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.delete("/ai-extractions/{extraction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_extraction(extraction_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        await service.delete_by_id(db, extraction_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))