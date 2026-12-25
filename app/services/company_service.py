from sqlalchemy.ext.asyncio import AsyncSession

from app.models.company import Company
from app.repositories.company_repository import CompanyRepository
from app.schemas.company_schema import UpdatePlanRequest
from app.services.crud_service import CRUDService


class CompanyService(CRUDService[Company]):
    not_found_message = "Empresa não encontrada"

    def __init__(self):
        self.repo = CompanyRepository()

    async def company_id_of(self, db: AsyncSession, obj: Company) -> int:
        return obj.id

    async def update_plan(self, db: AsyncSession, company: Company, data: UpdatePlanRequest) -> Company:
        company.plan = data.plan
        if data.subscription_status:
            company.subscription_status = data.subscription_status
        if data.stripe_subscription_id:
            company.stripe_subscription_id = data.stripe_subscription_id
        return await self.repo.update(db, company)
