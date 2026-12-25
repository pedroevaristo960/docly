from fastapi import APIRouter, status

from app.core.errors import ForbiddenError
from app.core.permissions import is_superadmin
from app.routes.common import DB, AdminUser, CurrentUser, Page, SuperadminUser, page_response
from app.schemas.company_schema import CompanyCreate, CompanyResponse, CompanyUpdate, UpdatePlanRequest
from app.schemas.standard_responses import CreatedResponse, DeletedResponse, OperationResponse, UpdatedResponse
from app.services.company_service import CompanyService

router = APIRouter(prefix="/companies", tags=["Companies"])
service = CompanyService()


@router.post("", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_company(data: CompanyCreate, db: DB, _: SuperadminUser):
    company = await service.create(db, data)
    return CreatedResponse(message="Empresa criada com sucesso", data=CompanyResponse.model_validate(company))


@router.get("", response_model=OperationResponse)
async def get_companies(db: DB, _: SuperadminUser, params: Page):
    """Apenas superadmin pode listar todas as empresas."""
    result = await service.get_page(db, page=params.page, limit=params.limit)
    return page_response("Empresas listadas com sucesso", CompanyResponse, result, params)


@router.get("/{company_id}", response_model=OperationResponse)
async def get_company(company_id: int, db: DB, current_user: CurrentUser):
    company = await service.get_for_user(db, company_id, current_user)
    return OperationResponse(message="Empresa obtida com sucesso", data=CompanyResponse.model_validate(company))


@router.put("/{company_id}", response_model=UpdatedResponse)
async def update_company(company_id: int, data: CompanyUpdate, db: DB, current_user: AdminUser):
    """O admin da empresa altera os dados gerais; o plano e a subscrição são só do superadmin."""
    company = await service.get_for_user(db, company_id, current_user)
    if not is_superadmin(current_user):
        for field in ("plan", "subscription_status"):
            value = getattr(data, field)
            if value is not None and value != getattr(company, field):
                raise ForbiddenError("Só um superadmin pode alterar o plano ou a subscrição")
    company = await service.update(db, company, data)
    return UpdatedResponse(message="Empresa atualizada com sucesso", data=CompanyResponse.model_validate(company))


@router.post("/{company_id}/plan", response_model=UpdatedResponse)
async def update_company_plan(company_id: int, data: UpdatePlanRequest, db: DB, _: SuperadminUser):
    """Apenas superadmin pode alterar o plano das empresas."""
    company = await service.update_plan(db, await service.get_by_id(db, company_id), data)
    return UpdatedResponse(
        message=f"Plano atualizado para '{data.plan}' com sucesso", data=CompanyResponse.model_validate(company)
    )


@router.delete("/{company_id}", response_model=DeletedResponse)
async def delete_company(company_id: int, db: DB, _: SuperadminUser):
    """Apenas superadmin. Apaga também utilizadores, documentos e faturas da empresa."""
    await service.delete(db, await service.get_by_id(db, company_id))
    return DeletedResponse(message="Empresa apagada com sucesso", deleted_id=company_id, resource_type="company")
