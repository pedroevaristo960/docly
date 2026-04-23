"""
Rotas de Dashboard e Analytics.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, get_current_admin
from app.models.user import User
from app.services.dashboard_service import DashboardService

router = APIRouter(tags=["Dashboard"])

@router.get("/dashboard/summary")
async def get_dashboard_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: int | None = Query(None, description="Filtrar por empresa (opcional)")
):
    """
    Obter resumo geral de faturas.
    
    Query parameters:
    - company_id (opcional): Filtrar por empresa
    
    Returns:
    ```json
    {
      "total_invoices": 1450,
      "total_value": "125450.00",
      "avg_invoice_value": "86.51",
      "verified": 1200,
      "pending_verification": 250,
      "status_breakdown": {
        "processed": 1200,
        "needs_review": 200,
        "failed": 50
      }
    }
    ```
    """
    # Se é membro, filtrar só pela sua empresa
    if current_user.role == "member" and current_user.company_id:
        company_id = current_user.company_id
    
    summary = await DashboardService.get_summary(db, company_id)
    return summary

@router.get("/dashboard/monthly-trend")
async def get_monthly_trend(
    year: int = Query(2026),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: int | None = Query(None)
):
    """
    Obter trend mensal de faturas.
    
    Query parameters:
    - year: Ano para filtrar (ex: 2026)
    - company_id (opcional): Filtrar por empresa
    
    Returns:
    ```json
    [
      {
        "month": 1,
        "month_name": "Janeiro",
        "invoice_count": 150,
        "total_value": "12450.00"
      },
      {
        "month": 4,
        "month_name": "Abril",
        "invoice_count": 120,
        "total_value": "9850.00"
      }
    ]
    ```
    """
    # Se é membro, filtrar só pela sua empresa
    if current_user.role == "member" and current_user.company_id:
        company_id = current_user.company_id
    
    trend = await DashboardService.get_monthly_trend(db, year, company_id)
    return trend

@router.get("/dashboard/top-suppliers")
async def get_top_suppliers(
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: int | None = Query(None)
):
    """
    Obter top fornecedores por valor total.
    
    Query parameters:
    - limit: Número de fornecedores (1-100, default 10)
    - company_id (opcional): Filtrar por empresa
    
    Returns:
    ```json
    [
      {
        "supplier_name": "Acme Corp",
        "invoice_count": 45,
        "total_value": "25450.00",
        "avg_value": "565.56"
      }
    ]
    ```
    """
    # Se é membro, filtrar só pela sua empresa
    if current_user.role == "member" and current_user.company_id:
        company_id = current_user.company_id
    
    suppliers = await DashboardService.get_top_suppliers(db, limit, company_id)
    return suppliers

@router.get("/dashboard/status-distribution")
async def get_status_distribution(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: int | None = Query(None)
):
    """
    Obter distribuição de status das faturas.
    
    Query parameters:
    - company_id (opcional): Filtrar por empresa
    
    Returns:
    ```json
    {
      "processed": 1200,
      "needs_review": 200,
      "failed": 50,
      "uploaded": 100
    }
    ```
    """
    # Se é membro, filtrar só pela sua empresa
    if current_user.role == "member" and current_user.company_id:
        company_id = current_user.company_id
    
    distribution = await DashboardService.get_status_distribution(db, company_id)
    return distribution

@router.get("/dashboard/full")
async def get_full_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: int | None = Query(None),
    year: int = Query(2026)
):
    """
    Obter dashboard completo com todos os dados consolidados.
    
    Query parameters:
    - company_id (opcional): Filtrar por empresa
    - year: Ano para trend (ex: 2026)
    
    Returns:
    ```json
    {
      "summary": {...},
      "monthly_trend": [...],
      "top_suppliers": [...],
      "status_distribution": {...}
    }
    ```
    """
    # Se é membro, filtrar só pela sua empresa
    if current_user.role == "member" and current_user.company_id:
        company_id = current_user.company_id
    
    summary = await DashboardService.get_summary(db, company_id)
    monthly_trend = await DashboardService.get_monthly_trend(db, year, company_id)
    top_suppliers = await DashboardService.get_top_suppliers(db, 10, company_id)
    status_distribution = await DashboardService.get_status_distribution(db, company_id)
    
    return {
        "summary": summary,
        "monthly_trend": monthly_trend,
        "top_suppliers": top_suppliers,
        "status_distribution": status_distribution,
    }
