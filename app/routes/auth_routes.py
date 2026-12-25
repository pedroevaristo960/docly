from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import UnauthorizedError
from app.core.security import create_access_token, verify_password
from app.repositories.user_repository import UserRepository
from app.routes.common import DB, CurrentUser
from app.schemas.standard_responses import OperationResponse
from app.schemas.user_schema import PasswordChange, UserResponse
from app.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["Auth"])
users = UserRepository()
service = UserService()


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


async def _authenticate(db: AsyncSession, email: str, password: str) -> TokenResponse:
    user = await users.get_by_email(db, email)
    if user is None or not verify_password(password, user.password):
        raise UnauthorizedError("Email ou senha incorretos")
    return TokenResponse(access_token=create_access_token({"sub": str(user.id)}))


@router.post("/login", response_model=TokenResponse)
async def login(credentials: LoginRequest, db: DB):
    return await _authenticate(db, credentials.email, credentials.password)


@router.post("/token", response_model=TokenResponse)
async def token(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DB):
    """Login por formulário, usado pelo botão **Authorize** do Swagger (username = email)."""
    return await _authenticate(db, form.username, form.password)


@router.get("/me", response_model=OperationResponse)
async def me(current_user: CurrentUser):
    """Dados do utilizador autenticado."""
    return OperationResponse(
        message="Utilizador obtido com sucesso", data=UserResponse.model_validate(current_user)
    )


@router.post("/change-password", response_model=OperationResponse)
async def change_password(data: PasswordChange, db: DB, current_user: CurrentUser):
    await service.change_password(db, current_user, data.current_password, data.new_password)
    return OperationResponse(message="Password alterada com sucesso")
