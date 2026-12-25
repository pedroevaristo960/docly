from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import BadRequestError, ConflictError, ForbiddenError
from app.core.permissions import ensure_company_access, is_superadmin
from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserUpdate
from app.services.crud_service import CRUDService


class UserService(CRUDService[User]):
    not_found_message = "Utilizador não encontrado"

    def __init__(self):
        self.repo = UserRepository()

    async def get_for_user(self, db: AsyncSession, id: int, user: User) -> User:
        # Cada um vê sempre a própria conta, mesmo sem empresa.
        return user if id == user.id else await super().get_for_user(db, id, user)

    async def get_manageable(self, db: AsyncSession, id: int, actor: User) -> User:
        """Conta que `actor` pode administrar."""
        target = await self.get_by_id(db, id)
        ensure_company_access(actor, target.company_id)
        if is_superadmin(target) and not is_superadmin(actor):
            raise ForbiddenError("Só um superadmin pode gerir contas superadmin")
        return target

    async def create_user(self, db: AsyncSession, data: UserCreate, actor: User) -> User:
        values = data.model_dump()
        if not is_superadmin(actor):
            if data.role == "superadmin":
                raise ForbiddenError("Só um superadmin pode criar contas superadmin")
            if actor.company_id is None:
                raise ForbiddenError("A tua conta ainda não está associada a uma empresa")
            values["company_id"] = actor.company_id
        await self._ensure_email_free(db, data.email)
        values["password"] = get_password_hash(data.password)
        return await self.repo.create(db, User(**values))

    async def update_user(self, db: AsyncSession, user_id: int, data: UserUpdate, actor: User) -> User:
        changes = data.model_dump(exclude_unset=True)
        if user_id == actor.id:
            target = actor
        elif actor.role in ("superadmin", "admin"):
            target = await self.get_manageable(db, user_id, actor)
        else:
            raise ForbiddenError("Não tens permissão para atualizar este utilizador")

        # Reenviar o valor atual é aceite: os formulários costumam mandar o objeto todo.
        for field in ("name", "email", "password", "role"):
            if field in changes and changes[field] is None:
                raise BadRequestError(f"O campo '{field}' não pode ser nulo")
        if "role" in changes and changes["role"] != target.role:
            if target is actor:
                raise ForbiddenError("Não podes alterar o teu próprio papel")
            if changes["role"] == "superadmin" and not is_superadmin(actor):
                raise ForbiddenError("Só um superadmin pode atribuir o papel superadmin")
        if "company_id" in changes and changes["company_id"] != target.company_id and not is_superadmin(actor):
            raise ForbiddenError("Só um superadmin pode mudar a empresa de um utilizador")
        if "email" in changes and changes["email"] != target.email:
            await self._ensure_email_free(db, changes["email"])
        if "password" in changes:
            changes["password"] = get_password_hash(changes["password"])

        for key, value in changes.items():
            setattr(target, key, value)
        return await self.repo.update(db, target)

    async def delete_user(self, db: AsyncSession, user_id: int, actor: User) -> None:
        if user_id == actor.id:
            raise BadRequestError("Não podes apagar a tua própria conta")
        await self.repo.delete(db, await self.get_manageable(db, user_id, actor))

    async def change_password(self, db: AsyncSession, user: User, current: str, new: str) -> None:
        if not verify_password(current, user.password):
            raise BadRequestError("A password atual está incorreta")
        user.password = get_password_hash(new)
        await self.repo.update(db, user)

    async def assign_company(self, db: AsyncSession, user_id: int, company_id: int) -> User:
        user = await self.get_by_id(db, user_id)
        user.company_id = company_id
        return await self.repo.update(db, user)

    async def _ensure_email_free(self, db: AsyncSession, email: str) -> None:
        if await self.repo.get_by_email(db, email):
            raise ConflictError("Email já está em uso")
