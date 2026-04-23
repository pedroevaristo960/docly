from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, get_current_admin
from app.models.user import User
from app.services.user_service import UserService
from app.schemas.user_schema import UserCreate, UserUpdate, UserResponse
from app.schemas.standard_responses import CreatedResponse, UpdatedResponse, DeletedResponse
from app.core.errors import NotFoundError, BadRequestError

router = APIRouter(tags=["Users"])
service = UserService()

@router.post("/user/register", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_user(data: UserCreate, db: AsyncSession = Depends(get_db)):
    try:
        user = await service.create_user(db, data)
        return CreatedResponse(
            message="Usuário criado com sucesso",
            data=UserResponse.model_validate(user)
        )
    except BadRequestError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("/user/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return await service.get_user(db, user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/users", response_model=List[UserResponse])
async def get_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    return await service.get_all_users(db)

@router.delete("/user/{user_id}", response_model=DeletedResponse, status_code=status.HTTP_200_OK)
async def delete_user(
    user_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    try:
        await service.delete_user(db, user_id)
        return DeletedResponse(
            message="Usuário apagado com sucesso",
            deleted_id=user_id,
            resource_type="user"
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.put("/user/{user_id}", response_model=UpdatedResponse)
async def update_user(
    user_id: int, 
    data: UserUpdate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        user = await service.update_user(db, user_id, data)
        return UpdatedResponse(
            message="Usuário atualizado com sucesso",
            data=UserResponse.model_validate(user)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.patch("/user/{user_id}/assign-company/{company_id}", response_model=UpdatedResponse)
async def assign_company(
    user_id: int, 
    company_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    try:
        user = await service.assign_company(db, user_id, company_id)
        return UpdatedResponse(
            message="Empresa atribuída ao usuário com sucesso",
            data=UserResponse.model_validate(user)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))