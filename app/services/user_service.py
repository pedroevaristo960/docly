from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserUpdate
from app.core.security import get_password_hash
from app.core.errors import NotFoundError, BadRequestError

class UserService:
    def __init__(self):
        self.repo = UserRepository()

    async def create_user(self, db: AsyncSession, data: UserCreate) -> User:
        existing_user = await self.repo.get_by_email(db, data.email)
        if existing_user:
            raise BadRequestError("Email já está em uso")
            
        user_data = data.model_dump()
        user_data["password"] = get_password_hash(user_data["password"])
        user = User(**user_data)
        return await self.repo.create(db, user)

    async def get_user(self, db: AsyncSession, user_id: int) -> User:
        user = await self.repo.get_by_id(db, user_id)
        if not user:
            raise NotFoundError("Utilizador não encontrado")
        return user

    async def get_all_users(self, db: AsyncSession) -> list[User]:
        return await self.repo.get_all(db)

    async def get_users_by_company(self, db: AsyncSession, company_id: int) -> list[User]:
        return await self.repo.get_by_company(db, company_id)

    async def delete_user(self, db: AsyncSession, user_id: int):
        user = await self.get_user(db, user_id)
        await self.repo.delete(db, user)
        return {"message": "Utilizador apagado com sucesso"}

    async def update_user(self, db: AsyncSession, user_id: int, data: UserUpdate) -> User:
        user = await self.get_user(db, user_id)
        update_data = data.model_dump(exclude_unset=True)
        
        if "password" in update_data:
            update_data["password"] = get_password_hash(update_data["password"])
            
        for key, value in update_data.items():
            setattr(user, key, value)
            
        return await self.repo.update(db, user)

    async def assign_company(self, db: AsyncSession, user_id: int, company_id: int) -> User:
        user = await self.get_user(db, user_id)
        user.company_id = company_id
        return await self.repo.update(db, user)