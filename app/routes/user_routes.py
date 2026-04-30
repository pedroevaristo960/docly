from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, get_current_admin, get_current_superadmin
from app.models.user import User
from app.services.user_service import UserService
from app.schemas.user_schema import UserCreate, UserUpdate, UserResponse
from app.schemas.standard_responses import CreatedResponse, UpdatedResponse, DeletedResponse, OperationResponse
from app.core.errors import NotFoundError, BadRequestError

router = APIRouter(tags=["Users"])
service = UserService()

@router.post("/users/register", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_user(data: UserCreate, db: AsyncSession = Depends(get_db)):
    try:
        user = await service.create_user(db, data)
        return CreatedResponse(
            message="Usuário criado com sucesso",
            data=UserResponse.model_validate(user)
        )
    except BadRequestError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("/users/{user_id}", response_model=OperationResponse)
async def get_user(
    user_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        user = await service.get_user(db, user_id)
        # Tenancy check: Company admins or members can only see users of their own company
        if current_user.role != "superadmin" and user.company_id != current_user.company_id:
            raise HTTPException(status_code=403, detail="Não tens permissão para ver utilizadores de outra empresa")
            
        return OperationResponse(
            message="Utilizador obtido com sucesso",
            data=UserResponse.model_validate(user)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/users", response_model=OperationResponse)
async def get_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """
    Listar utilizadores.
    Superadmin vê todos.
    Admin de empresa vê apenas os da sua empresa.
    """
    if current_user.role == "superadmin":
        users = await service.get_all_users(db)
    else:
        # Se for admin de empresa, filtrar por company_id
        users = await service.get_users_by_company(db, current_user.company_id)
        
    return OperationResponse(
        message="Utilizadores listados com sucesso",
        data=[UserResponse.model_validate(u) for u in users]
    )

@router.delete("/users/{user_id}", response_model=DeletedResponse, status_code=status.HTTP_200_OK)
async def delete_user(
    user_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    try:
        user = await service.get_user(db, user_id)
        # Tenancy check
        if current_user.role != "superadmin" and user.company_id != current_user.company_id:
            raise HTTPException(status_code=403, detail="Não tens permissão para apagar utilizadores de outra empresa")
            
        await service.delete_user(db, user_id)
        return DeletedResponse(
            message="Usuário apagado com sucesso",
            deleted_id=user_id,
            resource_type="user"
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.put("/users/{user_id}", response_model=UpdatedResponse)
async def update_user(
    user_id: int, 
    data: UserUpdate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        # Apenas o próprio ou um admin pode atualizar
        if current_user.id != user_id and current_user.role not in ["superadmin", "admin"]:
            raise HTTPException(status_code=403, detail="Não tens permissão para atualizar este utilizador")
            
        user = await service.update_user(db, user_id, data)
        return UpdatedResponse(
            message="Usuário atualizado com sucesso",
            data=UserResponse.model_validate(user)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.patch("/users/{user_id}/assign-company/{company_id}", response_model=UpdatedResponse)
async def assign_company(
    user_id: int, 
    company_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_superadmin)
):
    """Apenas superadmin pode mover utilizadores entre empresas."""
    try:
        user = await service.assign_company(db, user_id, company_id)
        return UpdatedResponse(
            message="Empresa atribuída ao usuário com sucesso",
            data=UserResponse.model_validate(user)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))