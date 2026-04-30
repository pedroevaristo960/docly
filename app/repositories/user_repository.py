from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.base_repository import BaseRepository
from app.models.user import User


class UserRepository(BaseRepository[User]):
    def __init__(self):
        super().__init__(User)

    async def get_by_email(self, db: AsyncSession, email: str) -> User | None:
        result = await db.execute(select(User).filter(User.email == email))
        return result.scalars().first()

    async def get_by_company(self, db: AsyncSession, company_id: int) -> list[User]:
        result = await db.execute(select(User).filter(User.company_id == company_id))
        return result.scalars().all()