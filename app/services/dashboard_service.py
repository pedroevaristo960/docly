"""
Serviço de Dashboard e Analytics.
"""

from decimal import Decimal
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, and_

from app.models.invoice import Invoice, InvoiceStatus
from app.models.company import Company


class DashboardService:
    """Serviço para gerar dados de dashboard e analytics."""

    @staticmethod
    async def get_summary(db: AsyncSession, company_id: int | None = None):
        """
        Obter resumo de faturas (totalizações, contagens, etc).
        
        Args:
            db: Sessão do banco
            company_id: Se especificado, filtrar por empresa
        
        Returns:
            Dict com resumo de dados
        """
        query = select(Invoice)
        if company_id:
            query = query.where(Invoice.company_id == company_id)

        result = await db.execute(query)
        invoices = result.scalars().all()

        # Calcular totais
        total_invoices = len(invoices)
        total_value = Decimal(0)
        status_counts = {}

        for invoice in invoices:
            total_value += invoice.total
            status = str(invoice.status.value if hasattr(invoice.status, "value") else invoice.status)
            status_counts[status] = status_counts.get(status, 0) + 1

        # Invoices verificadas
        verified_count = sum(1 for inv in invoices if inv.is_verified)

        # Média por fatura
        avg_invoice_value = float(total_value) / total_invoices if total_invoices > 0 else 0

        return {
            "total_invoices": total_invoices,
            "total_value": f"{float(total_value):.2f}",
            "avg_invoice_value": f"{avg_invoice_value:.2f}",
            "verified": verified_count,
            "pending_verification": total_invoices - verified_count,
            "status_breakdown": status_counts,
        }

    @staticmethod
    async def get_monthly_trend(db: AsyncSession, year: int, company_id: int | None = None):
        """
        Obter trend mensal de faturas.
        
        Args:
            db: Sessão do banco
            year: Ano para filtrar
            company_id: Se especificado, filtrar por empresa
        
        Returns:
            Lista com dados por mês
        """
        query = select(
            func.month(Invoice.issue_date).label("month"),
            func.count(Invoice.id).label("count"),
            func.sum(Invoice.total).label("total_value")
        )

        conditions = [
            func.year(Invoice.issue_date) == year,
            Invoice.issue_date.isnot(None)
        ]

        if company_id:
            conditions.append(Invoice.company_id == company_id)

        query = query.where(and_(*conditions))
        query = query.group_by(func.month(Invoice.issue_date))
        query = query.order_by(func.month(Invoice.issue_date))

        result = await db.execute(query)
        rows = result.all()

        # Formatar resposta
        months_data = []
        for row in rows:
            months_data.append({
                "month": row.month,
                "month_name": self._get_month_name(row.month),
                "invoice_count": row.count,
                "total_value": f"{float(row.total_value or 0):.2f}",
            })

        return months_data

    @staticmethod
    async def get_top_suppliers(db: AsyncSession, limit: int = 10, company_id: int | None = None):
        """
        Obter top fornecedores por valor total.
        
        Args:
            db: Sessão do banco
            limit: Número de fornecedores a retornar
            company_id: Se especificado, filtrar por empresa
        
        Returns:
            Lista de fornecedores com totalizações
        """
        query = select(
            Invoice.supplier_name,
            func.count(Invoice.id).label("invoice_count"),
            func.sum(Invoice.total).label("total_value"),
            func.avg(Invoice.total).label("avg_value")
        )

        conditions = [Invoice.supplier_name.isnot(None)]

        if company_id:
            conditions.append(Invoice.company_id == company_id)

        query = query.where(and_(*conditions))
        query = query.group_by(Invoice.supplier_name)
        query = query.order_by(func.sum(Invoice.total).desc())
        query = query.limit(limit)

        result = await db.execute(query)
        rows = result.all()

        # Formatar resposta
        suppliers = []
        for row in rows:
            suppliers.append({
                "supplier_name": row.supplier_name,
                "invoice_count": row.invoice_count,
                "total_value": f"{float(row.total_value or 0):.2f}",
                "avg_value": f"{float(row.avg_value or 0):.2f}",
            })

        return suppliers

    @staticmethod
    async def get_status_distribution(db: AsyncSession, company_id: int | None = None):
        """
        Obter distribuição de status de faturas.
        
        Args:
            db: Sessão do banco
            company_id: Se especificado, filtrar por empresa
        
        Returns:
            Dict com contagem por status
        """
        query = select(
            Invoice.status,
            func.count(Invoice.id).label("count")
        )

        conditions = []
        if company_id:
            conditions.append(Invoice.company_id == company_id)

        if conditions:
            query = query.where(and_(*conditions))

        query = query.group_by(Invoice.status)

        result = await db.execute(query)
        rows = result.all()

        # Formatar resposta
        distribution = {}
        for row in rows:
            status = str(row.status.value if hasattr(row.status, "value") else row.status)
            distribution[status] = row.count

        return distribution

    @staticmethod
    def _get_month_name(month: int) -> str:
        """Converter número do mês em nome em português."""
        months = {
            1: "Janeiro",
            2: "Fevereiro",
            3: "Março",
            4: "Abril",
            5: "Maio",
            6: "Junho",
            7: "Julho",
            8: "Agosto",
            9: "Setembro",
            10: "Outubro",
            11: "Novembro",
            12: "Dezembro",
        }
        return months.get(month, f"Mês {month}")
