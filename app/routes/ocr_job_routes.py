from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.ocr_job_service import OCRJobService
from app.schemas.ocr_job_schema import OCRJobCreate, OCRJobUpdate, OCRJobResponse
from app.schemas.standard_responses import CreatedResponse, UpdatedResponse, DeletedResponse
from app.core.errors import NotFoundError

router = APIRouter(tags=["OCR Jobs"])
service = OCRJobService()

@router.post("/ocr-jobs", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_ocr_job(data: OCRJobCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        job = await service.create(db, data)
        return CreatedResponse(
            message="Tarefa de OCR criada com sucesso",
            data=OCRJobResponse.model_validate(job)
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Erro ao criar tarefa: {str(e)}")

@router.get("/ocr-jobs/{job_id}", response_model=OCRJobResponse)
async def get_ocr_job(job_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return await service.get_by_id(db, job_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/ocr-jobs", response_model=List[OCRJobResponse])
async def get_ocr_jobs(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.get_all(db)

@router.put("/ocr-jobs/{job_id}", response_model=UpdatedResponse)
async def update_ocr_job(job_id: int, data: OCRJobUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        job = await service.update_by_id(db, job_id, data)
        return UpdatedResponse(
            message="Tarefa de OCR atualizada com sucesso",
            data=OCRJobResponse.model_validate(job)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.delete("/ocr-jobs/{job_id}", response_model=DeletedResponse, status_code=status.HTTP_200_OK)
async def delete_ocr_job(job_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        await service.delete_by_id(db, job_id)
        return DeletedResponse(
            message="Tarefa de OCR apagada com sucesso",
            deleted_id=job_id,
            resource_type="ocr_job"
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))