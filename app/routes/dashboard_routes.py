"""Dashboard e estatísticas. `company_id` só tem efeito para superadmin."""
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.permissions import company_scope
from app.routes.common import DB, CurrentUser
from app.schemas.standard_responses import OperationResponse
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _scope(current_user: CurrentUser, company_id: int | None = None) -> int | None:
    return company_scope(current_user, company_id)


def _year(year: int | None = Query(None, ge=1900, le=9999, description="Por omissão, o ano atual")) -> int:
    return year or datetime.now(timezone.utc).year


Scope = Annotated[int | None, Depends(_scope)]
Year = Annotated[int, Depends(_year)]


@router.get("/summary", response_model=OperationResponse)
async def get_dashboard_summary(db: DB, scope: Scope):
    return OperationResponse(
        message="Resumo do dashboard obtido com sucesso", data=await DashboardService.get_summary(db, scope)
    )


@router.get("/monthly-trend", response_model=OperationResponse)
async def get_monthly_trend(db: DB, scope: Scope, year: Year):
    return OperationResponse(
        message="Tendência mensal obtida com sucesso",
        data=await DashboardService.get_monthly_trend(db, year, scope),
    )


@router.get("/top-suppliers")
async def get_top_suppliers(db: DB, scope: Scope, limit: int = Query(10, ge=1, le=100)) -> list[dict]:
    """Fornecedores por valor total (lista simples, sem envelope)."""
    return await DashboardService.get_top_suppliers(db, limit, scope)


@router.get("/status-distribution")
async def get_status_distribution(db: DB, scope: Scope) -> dict[str, int]:
    """Número de faturas por estado (objeto simples, sem envelope)."""
    return await DashboardService.get_status_distribution(db, scope)


@router.get("/full", response_model=OperationResponse)
async def get_full_dashboard(db: DB, scope: Scope, year: Year):
    return OperationResponse(
        message="Dashboard completo obtido com sucesso",
        data={
            "summary": await DashboardService.get_summary(db, scope),
            "monthly_trend": await DashboardService.get_monthly_trend(db, year, scope),
            "top_suppliers": await DashboardService.get_top_suppliers(db, 10, scope),
            "status_distribution": await DashboardService.get_status_distribution(db, scope),
        },
    )
