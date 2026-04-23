"""
Rotas de exportação de faturas (PDF, Excel, etc).
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.invoice import Invoice
from app.models.company import Company
from app.services.export_service import ExportService
from app.services.invoice_service import InvoiceService
from app.core.errors import NotFoundError

router = APIRouter(tags=["Export"])
service = InvoiceService()

@router.get("/invoices/{invoice_id}/export/pdf")
async def export_invoice_pdf(
    invoice_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Exportar uma única fatura em PDF.
    
    Returns:
        PDF file
    """
    try:
        invoice = await service.get_by_id(db, invoice_id)
    except NotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Fatura não encontrada")

    # Obter empresa para cabeçalho
    result = await db.execute(select(Company).where(Company.id == invoice.company_id))
    company = result.scalars().first()

    pdf_bytes = await ExportService.export_to_pdf([invoice], company)

    return StreamingResponse(
        iter([pdf_bytes]),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=fatura_{invoice_id}.pdf"}
    )

@router.get("/invoices/{invoice_id}/export/excel")
async def export_invoice_excel(
    invoice_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Exportar uma única fatura em Excel.
    
    Returns:
        Excel file (.xlsx)
    """
    try:
        invoice = await service.get_by_id(db, invoice_id)
    except NotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Fatura não encontrada")

    # Obter empresa para cabeçalho
    result = await db.execute(select(Company).where(Company.id == invoice.company_id))
    company = result.scalars().first()

    excel_bytes = await ExportService.export_to_excel([invoice], company)

    return StreamingResponse(
        iter([excel_bytes]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=fatura_{invoice_id}.xlsx"}
    )

@router.post("/invoices/export/bulk")
async def export_invoices_bulk(
    format: str = Query("excel", enum=["excel", "pdf"]),
    ids: str = Query(..., description="IDs separados por vírgula (ex: 1,2,3)"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Exportar múltiplas faturas.
    
    Query params:
    - format: "excel" ou "pdf"
    - ids: IDs das faturas separadas por vírgula (ex: 1,2,3)
    
    Returns:
        Arquivo no formato especificado
    """
    try:
        invoice_ids = [int(id.strip()) for id in ids.split(",")]
    except ValueError:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="IDs inválidos")

    # Obter faturas
    result = await db.execute(select(Invoice).where(Invoice.id.in_(invoice_ids)))
    invoices = result.scalars().all()

    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nenhuma fatura encontrada")

    # Obter empresa (usa a primeira fatura)
    result = await db.execute(select(Company).where(Company.id == invoices[0].company_id))
    company = result.scalars().first()

    if format == "pdf":
        file_bytes = await ExportService.export_to_pdf(invoices, company)
        media_type = "application/pdf"
        filename = "faturas_export.pdf"
    else:  # excel
        file_bytes = await ExportService.export_to_excel(invoices, company)
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = "faturas_export.xlsx"

    return StreamingResponse(
        iter([file_bytes]),
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/invoices/company/{company_id}/export/{format}")
async def export_company_invoices(
    company_id: int,
    format: str = "excel",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Exportar todas as faturas de uma empresa.
    
    Args:
        company_id: ID da empresa
        format: "excel" ou "pdf"
    
    Returns:
        Arquivo no formato especificado
    """
    if format not in ["excel", "pdf"]:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Formato inválido (excel ou pdf)")

    # Obter faturas da empresa
    result = await db.execute(select(Invoice).where(Invoice.company_id == company_id))
    invoices = result.scalars().all()

    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nenhuma fatura encontrada para esta empresa")

    # Obter empresa
    company_result = await db.execute(select(Company).where(Company.id == company_id))
    company = company_result.scalars().first()

    if format == "pdf":
        file_bytes = await ExportService.export_to_pdf(invoices, company)
        media_type = "application/pdf"
        filename = f"faturas_{company.name}.pdf"
    else:  # excel
        file_bytes = await ExportService.export_to_excel(invoices, company)
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = f"faturas_{company.name}.xlsx"

    return StreamingResponse(
        iter([file_bytes]),
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
