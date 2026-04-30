from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.ai_extraction_service import AIExtractionService
from app.services.ai.ai_extraction_service import AIExtractionPipeline
from app.schemas.ai_extraction_schema import AIExtractionCreate, AIExtractionUpdate, AIExtractionResponse, ProcessDocumentRequest
from app.schemas.standard_responses import CreatedResponse, UpdatedResponse, DeletedResponse, OperationResponse
from app.core.errors import NotFoundError

router = APIRouter(tags=["AI Extractions"])
service = AIExtractionService()

@router.post("/ai-extractions", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_extraction(data: AIExtractionCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        extraction = await service.create(db, data)
        return CreatedResponse(
            message="Extração IA criada com sucesso",
            data=AIExtractionResponse.model_validate(extraction)
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Erro ao criar extração: {str(e)}")

@router.post("/ai-extractions/process", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def process_and_create_extraction(
    request: ProcessDocumentRequest, 
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """
    Example usage of the new AI Service Layer Pipeline.
    """
    pipeline = AIExtractionPipeline()
    
    try:
        # Process OCR text through the AI pipeline
        result = await pipeline.process_document(
            ocr_text=request.ocr_text, 
            doc_type=request.doc_type, 
            model_type=request.model_type,
            image_url=request.image_url
        )
        
        # Prepare data for the database
        extraction_data = AIExtractionCreate(
            document_id=request.document_id,
            raw_text=request.ocr_text,
            structured_json=result["structured_json"],
            model_used=result["model_used"],
            confidence=result["confidence"]
        )
        
        # Save to DB using existing CRUD service
        extraction = await service.create(db, extraction_data)
        return CreatedResponse(
            message="Documento processado e extração IA criada com sucesso",
            data=AIExtractionResponse.model_validate(extraction)
        )
        
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"AI processing failed: {str(e)}")

@router.get("/ai-extractions/{extraction_id}", response_model=OperationResponse)
async def get_extraction(extraction_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        extraction = await service.get_by_id(db, extraction_id)
        # Tenancy check via parent Document
        from app.services.document_service import DocumentService
        doc_service = DocumentService()
        doc = await doc_service.get_by_id(db, extraction.document_id)
        
        if current_user.role != "superadmin" and doc.company_id != current_user.company_id:
            raise HTTPException(status_code=403, detail="Não tens permissão para aceder a esta extração")
            
        return OperationResponse(
            message="Extração obtida com sucesso",
            data=AIExtractionResponse.model_validate(extraction)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/ai-extractions", response_model=OperationResponse)
async def get_extractions(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Apenas superadmin pode listar todas as extrações globalmente."""
    if current_user.role != "superadmin":
         raise HTTPException(status_code=403, detail="Aceda através do documento para ver extrações relacionadas")
         
    extractions = await service.get_all(db)
    return OperationResponse(
        message="Extrações listadas com sucesso",
        data=[AIExtractionResponse.model_validate(e) for e in extractions]
    )

@router.put("/ai-extractions/{extraction_id}", response_model=UpdatedResponse)
async def update_extraction(extraction_id: int, data: AIExtractionUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        extraction = await service.update_by_id(db, extraction_id, data)
        return UpdatedResponse(
            message="Extração IA atualizada com sucesso",
            data=AIExtractionResponse.model_validate(extraction)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.delete("/ai-extractions/{extraction_id}", response_model=DeletedResponse, status_code=status.HTTP_200_OK)
async def delete_extraction(extraction_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        await service.delete_by_id(db, extraction_id)
        return DeletedResponse(
            message="Extração IA apagada com sucesso",
            deleted_id=extraction_id,
            resource_type="ai_extraction"
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))