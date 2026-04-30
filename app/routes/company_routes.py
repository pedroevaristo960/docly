from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user, get_current_admin, get_current_superadmin
from app.models.user import User
from app.services.company_service import CompanyService, UpdatePlanRequest
from app.schemas.company_schema import CompanyCreate, CompanyUpdate, CompanyResponse
from app.schemas.standard_responses import CreatedResponse, UpdatedResponse, DeletedResponse, OperationResponse
from app.core.errors import NotFoundError

router = APIRouter(tags=["Companies"])
service = CompanyService()

@router.post("/companies", response_model=CreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_company(data: CompanyCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_superadmin)):
    company = await service.create_company(db, data)
    return CreatedResponse(
        message="Empresa criada com sucesso",
        data=CompanyResponse.model_validate(company)
    )

@router.get("/companies/{company_id}", response_model=OperationResponse)
async def get_company(company_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        # Tenancy check
        if current_user.role != "superadmin" and current_user.company_id != company_id:
            raise HTTPException(status_code=403, detail="Não tens permissão para aceder a dados de outra empresa")
            
        company = await service.get_company(db, company_id)
        return OperationResponse(
            message="Empresa obtida com sucesso",
            data=CompanyResponse.model_validate(company)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/companies", response_model=OperationResponse)
async def get_companies(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_superadmin)):
    """Apenas superadmin pode listar TODAS as empresas."""
    companies = await service.get_all_companies(db)
    return OperationResponse(
        message="Empresas listadas com sucesso",
        data=[CompanyResponse.model_validate(c) for c in companies]
    )

@router.put("/companies/{company_id}", response_model=UpdatedResponse)
async def update_company(company_id: int, data: CompanyUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_admin)):
    try:
        # Tenancy check
        if current_user.role != "superadmin" and current_user.company_id != company_id:
            raise HTTPException(status_code=403, detail="Não tens permissão para atualizar outra empresa")
            
        company = await service.update_company(db, company_id, data)
        return UpdatedResponse(
            message="Empresa atualizada com sucesso",
            data=CompanyResponse.model_validate(company)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.post("/companies/{company_id}/plan", response_model=UpdatedResponse)
async def update_company_plan(
    company_id: int, 
    data: UpdatePlanRequest, 
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(get_current_superadmin)
):
    """Apenas superadmin pode alterar o plano financeiro das empresas."""
    """
    Atualiza o plano de subscrição de uma empresa.
    
    - **company_id**: ID da empresa
    - **plan**: Novo plano (free, pro, business)
    - **subscription_status**: Status da subscrição (optional)
    - **stripe_subscription_id**: ID de subscrição Stripe (optional)
    """
    try:
        company = await service.update_plan(db, company_id, data)
        return UpdatedResponse(
            message=f"Plano atualizado para '{data.plan}' com sucesso",
            data=CompanyResponse.model_validate(company)
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.delete("/companies/{company_id}", response_model=DeletedResponse, status_code=status.HTTP_200_OK)
async def delete_company(company_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_superadmin)):
    """Apenas superadmin pode apagar empresas."""
    try:
        await service.delete_company(db, company_id)
        return DeletedResponse(
            message="Empresa apagada com sucesso",
            deleted_id=company_id,
            resource_type="company"
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
