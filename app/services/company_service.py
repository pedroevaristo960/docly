from sqlalchemy.ext.asyncio import AsyncSession
from app.models.company import Company
from app.repositories.company_repository import CompanyRepository
from app.core.errors import NotFoundError
from app.schemas.company_schema import CompanyCreate, CompanyUpdate

class CompanyService:
    def __init__(self):
        self.repo = CompanyRepository()

    async def create_company(self, db: AsyncSession, data: CompanyCreate) -> Company:
        company = Company(**data.model_dump())
        return await self.repo.create(db, company)

    async def get_company(self, db: AsyncSession, company_id: int) -> Company:
        company = await self.repo.get_by_id(db, company_id)
        if not company:
            raise NotFoundError("Empresa não encontrada")
        return company

    async def get_all_companies(self, db: AsyncSession) -> list[Company]:
        return await self.repo.get_all(db)

    async def update_company(self, db: AsyncSession, company_id: int, data: CompanyUpdate) -> Company:
        company = await self.get_company(db, company_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(company, key, value)
        return await self.repo.update(db, company)

    async def delete_company(self, db: AsyncSession, company_id: int):
        company = await self.get_company(db, company_id)
        await self.repo.delete(db, company)
        return {"message": "Empresa apagada"}

    async def delete_all_companies(self, db: AsyncSession):
        companies = await self.repo.get_all(db)
        if not companies:
            return {"message": "Nenhuma empresa para apagar"}
        for company in companies:
            await self.repo.delete(db, company)
        return {"message": f"{len(companies)} empresas apagadas"}
