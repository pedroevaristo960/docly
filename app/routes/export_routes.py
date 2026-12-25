"""Exportação de faturas em PDF e Excel."""
from typing import Literal

from fastapi import APIRouter, Query, Response

from app.core.errors import BadRequestError, NotFoundError
from app.core.permissions import company_scope, ensure_company_access
from app.models.company import Company
from app.models.invoice import Invoice
from app.repositories.invoice_repository import InvoiceRepository
from app.routes.common import DB, CurrentUser
from app.services.company_service import CompanyService
from app.services.export_service import ExportService
from app.services.invoice_service import InvoiceService

router = APIRouter(prefix="/invoices", tags=["Export"])
service = InvoiceService()
companies = CompanyService()
invoice_repo = InvoiceRepository()

ExportFormat = Literal["excel", "pdf"]
MAX_BULK = 500


async def _export(invoices: list[Invoice], company: Company | None, format: ExportFormat, name: str) -> Response:
    if format == "pdf":
        content = await ExportService.export_to_pdf(invoices, company)
        media_type, extension = "application/pdf", "pdf"
    else:
        content = await ExportService.export_to_excel(invoices, company)
        media_type, extension = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "xlsx"
    return Response(
        content, media_type=media_type, headers={"Content-Disposition": f'attachment; filename="{name}.{extension}"'}
    )


@router.get("/{invoice_id}/export/{format}", response_class=Response)
async def export_invoice(invoice_id: int, format: ExportFormat, db: DB, current_user: CurrentUser):
    """Exportar uma única fatura."""
    invoice = await service.get_for_user(db, invoice_id, current_user)
    company = await companies.get_by_id(db, invoice.company_id)
    return await _export([invoice], company, format, f"fatura_{invoice_id}")


@router.post("/export/bulk", response_class=Response)
async def export_invoices_bulk(
    db: DB,
    current_user: CurrentUser,
    format: ExportFormat = "excel",
    ids: str = Query(..., description="IDs separados por vírgula (ex.: 1,2,3)"),
):
    """Exportar várias faturas. As que não pertencem à empresa do utilizador são ignoradas."""
    try:
        invoice_ids = {int(value) for value in ids.split(",")}
    except ValueError:
        raise BadRequestError("IDs inválidos: usa números separados por vírgula")
    if len(invoice_ids) > MAX_BULK:
        raise BadRequestError(f"No máximo {MAX_BULK} faturas por exportação")

    conditions = service.build_filters(company_id=company_scope(current_user))
    invoices, _ = await service.get_page(db, Invoice.id.in_(invoice_ids), *conditions, limit=MAX_BULK)
    if not invoices:
        raise NotFoundError("Nenhuma fatura encontrada")

    # O nome da empresa só faz sentido no cabeçalho se for a mesma em todas.
    owners = {invoice.company_id for invoice in invoices}
    company = await companies.get_by_id(db, owners.pop()) if len(owners) == 1 else None
    return await _export(invoices, company, format, "faturas_export")


@router.get("/company/{company_id}/export/{format}", response_class=Response)
async def export_company_invoices(company_id: int, format: ExportFormat, db: DB, current_user: CurrentUser):
    """Exportar todas as faturas de uma empresa."""
    ensure_company_access(current_user, company_id)
    company = await companies.get_by_id(db, company_id)
    invoices = await invoice_repo.get_by_company(db, company_id)
    if not invoices:
        raise NotFoundError("Nenhuma fatura encontrada para esta empresa")
    return await _export(invoices, company, format, f"faturas_empresa_{company_id}")
