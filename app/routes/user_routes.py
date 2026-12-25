from fastapi import APIRouter, status

from app.core.permissions import company_scope
from app.models.user import User
from app.routes.common import DB, AdminUser, CurrentUser, Page, SuperadminUser, page_response
from app.schemas.standard_responses import CreatedResponse, DeletedResponse, OperationResponse, UpdatedResponse
from app.schemas.user_schema import UserCreate, UserResponse, UserUpdate
from app.services.company_service import CompanyService
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])
service = UserService()
companies = CompanyService()


@router.post("/register", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_user(data: UserCreate, db: DB, current_user: AdminUser):
    """Só administradores. Um admin de empresa cria sempre utilizadores na sua empresa."""
    user = await service.create_user(db, data, current_user)
    return CreatedResponse(message="Utilizador criado com sucesso", data=UserResponse.model_validate(user))


@router.get("", response_model=OperationResponse)
async def get_users(db: DB, current_user: AdminUser, params: Page, company_id: int | None = None):
    """Superadmin vê todos; admin de empresa vê apenas os da sua empresa."""
    scope = company_scope(current_user, company_id)
    conditions = [] if scope is None else [User.company_id == scope]
    result = await service.get_page(db, *conditions, page=params.page, limit=params.limit)
    return page_response("Utilizadores listados com sucesso", UserResponse, result, params)


@router.get("/{user_id}", response_model=OperationResponse)
async def get_user(user_id: int, db: DB, current_user: CurrentUser):
    user = await service.get_for_user(db, user_id, current_user)
    return OperationResponse(message="Utilizador obtido com sucesso", data=UserResponse.model_validate(user))


@router.put("/{user_id}", response_model=UpdatedResponse)
async def update_user(user_id: int, data: UserUpdate, db: DB, current_user: CurrentUser):
    """O próprio ou um administrador. `role` exige admin; `company_id` exige superadmin."""
    user = await service.update_user(db, user_id, data, current_user)
    return UpdatedResponse(message="Utilizador atualizado com sucesso", data=UserResponse.model_validate(user))


@router.delete("/{user_id}", response_model=DeletedResponse)
async def delete_user(user_id: int, db: DB, current_user: AdminUser):
    await service.delete_user(db, user_id, current_user)
    return DeletedResponse(message="Utilizador apagado com sucesso", deleted_id=user_id, resource_type="user")


@router.patch("/{user_id}/assign-company/{company_id}", response_model=UpdatedResponse)
async def assign_company(user_id: int, company_id: int, db: DB, _: SuperadminUser):
    """Apenas superadmin pode mover utilizadores entre empresas."""
    await companies.get_by_id(db, company_id)
    user = await service.assign_company(db, user_id, company_id)
    return UpdatedResponse(
        message="Empresa atribuída ao utilizador com sucesso", data=UserResponse.model_validate(user)
    )
