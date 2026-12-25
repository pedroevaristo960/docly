"""Indicadores e estatísticas das faturas. `company_id=None` abrange todas as empresas."""
from sqlalchemy import extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invoice import Invoice
from app.schemas.response_formatters import format_currency

MONTHS = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]


def _scope(company_id: int | None) -> list:
    return [] if company_id is None else [Invoice.company_id == company_id]


class DashboardService:
    @staticmethod
    async def get_summary(db: AsyncSession, company_id: int | None = None) -> dict:
        scope = _scope(company_id)
        total, value, average = (
            await db.execute(
                select(func.count(Invoice.id), func.sum(Invoice.total), func.avg(Invoice.total)).where(*scope)
            )
        ).one()
        verified = await db.scalar(select(func.count(Invoice.id)).where(*scope, Invoice.is_verified.is_(True)))
        by_currency = await db.execute(
            select(Invoice.currency, func.count(Invoice.id), func.sum(Invoice.total))
            .where(*scope)
            .group_by(Invoice.currency)
            .order_by(Invoice.currency)
        )
        return {
            "total_invoices": total,
            "total_value": format_currency(value or 0),
            "avg_invoice_value": format_currency(average or 0),
            "verified": verified,
            "pending_verification": total - verified,
            "status_breakdown": await DashboardService.get_status_distribution(db, company_id),
            # total_value soma moedas diferentes; este detalhe permite apresentá-las separadas.
            "totals_by_currency": [
                {"currency": currency or None, "invoice_count": count, "total_value": format_currency(amount)}
                for currency, count, amount in by_currency
            ],
        }

    @staticmethod
    async def get_monthly_trend(db: AsyncSession, year: int, company_id: int | None = None) -> list[dict]:
        month = extract("month", Invoice.issue_date)
        rows = await db.execute(
            select(month, func.count(Invoice.id), func.sum(Invoice.total))
            .where(*_scope(company_id), extract("year", Invoice.issue_date) == year)
            .group_by(month)
            .order_by(month)
        )
        return [
            {
                "month": int(number),
                "month_name": MONTHS[int(number) - 1],
                "invoice_count": count,
                "total_value": format_currency(value or 0),
            }
            for number, count, value in rows
        ]

    @staticmethod
    async def get_top_suppliers(db: AsyncSession, limit: int = 10, company_id: int | None = None) -> list[dict]:
        total = func.sum(Invoice.total)
        rows = await db.execute(
            select(Invoice.supplier_name, func.count(Invoice.id), total, func.avg(Invoice.total))
            .where(*_scope(company_id), Invoice.supplier_name.is_not(None))
            .group_by(Invoice.supplier_name)
            .order_by(total.desc())
            .limit(limit)
        )
        return [
            {
                "supplier_name": name,
                "invoice_count": count,
                "total_value": format_currency(value or 0),
                "avg_value": format_currency(average or 0),
            }
            for name, count, value, average in rows
        ]

    @staticmethod
    async def get_status_distribution(db: AsyncSession, company_id: int | None = None) -> dict[str, int]:
        rows = await db.execute(
            select(Invoice.status, func.count(Invoice.id)).where(*_scope(company_id)).group_by(Invoice.status)
        )
        return {getattr(status, "value", str(status)): count for status, count in rows}
