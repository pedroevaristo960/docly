from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.document_service import DocumentService
from app.schemas.document_schema import DocumentCreate, DocumentUpdate, DocumentResponse
from app.schemas.standard_responses import CreatedResponse, UpdatedResponse, DeletedResponse, OperationResponse
from app.core.errors import NotFoundError

router = APIRouter(tags=["Documents"])
service = DocumentService()

@router.post("/documents", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_document(data: DocumentCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        # Tenancy enforcement
        if current_user.role != "superadmin":
            data.company_id = current_user.company_id
            
        document = await service.create(db, data)
        return CreatedResponse(
            message="Documento criado com sucesso",
            data=DocumentResponse.model_validate(document)
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Erro ao criar documento: {str(e)}")

@router.get("/documents/{document_id}", response_model=OperationResponse)
async def get_document(document_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        document = await service.get_by_id(db, document_id)
        # Tenancy check
        if current_user.role != "superadmin" and document.company_id != current_user.company_id:
            raise HTTPException(status_code=403, detail="Não tens permissão para aceder a este documento")
            
        return OperationResponse(
            message="Documento obtido com sucesso",
            data=DocumentResponse.model_validate(document)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/documents", response_model=OperationResponse)
async def get_documents(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Listar documentos.
    Superadmin vê todos.
    Admin e Membro vêem apenas os da sua empresa.
    """
    if current_user.role == "superadmin":
        documents = await service.get_all(db)
    else:
        documents = await service.get_all_by_company(db, current_user.company_id)
        
    return OperationResponse(
        message="Documentos listados com sucesso",
        data=[DocumentResponse.model_validate(d) for d in documents]
    )

@router.put("/documents/{document_id}", response_model=UpdatedResponse)
async def update_document(document_id: int, data: DocumentUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        document = await service.get_by_id(db, document_id)
        # Tenancy check
        if current_user.role != "superadmin" and document.company_id != current_user.company_id:
            raise HTTPException(status_code=403, detail="Não tens permissão para atualizar este documento")
            
        document = await service.update_by_id(db, document_id, data)
        return UpdatedResponse(
            message="Documento atualizado com sucesso",
            data=DocumentResponse.model_validate(document)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.delete("/documents/{document_id}", response_model=DeletedResponse, status_code=status.HTTP_200_OK)
async def delete_document(document_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        document = await service.get_by_id(db, document_id)
        # Tenancy check
        if current_user.role != "superadmin" and document.company_id != current_user.company_id:
            raise HTTPException(status_code=403, detail="Não tens permissão para apagar este documento")
            
        await service.delete_by_id(db, document_id)
        return DeletedResponse(
            message="Documento apagado com sucesso",
            deleted_id=document_id,
            resource_type="document"
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
