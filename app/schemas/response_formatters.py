"""
Formatadores de resposta para garantir consistência de dados na API.
"""

from decimal import Decimal
from datetime import datetime
from typing import Any, Dict


def format_currency(value: Decimal | float | None, decimals: int = 2) -> str | None:
    """
    Formata valores monetários como string com N casas decimais.
    
    Args:
        value: Valor a formatar
        decimals: Número de casas decimais (default 2)
    
    Returns:
        String formatada (ex: "1234.50") ou None se valor não existe
    """
    if value is None:
        return None
    
    v = float(value)
    return f"{v:.{decimals}f}"


def format_datetime_iso(dt: datetime | None) -> str | None:
    """
    Formata datetime em ISO8601 com timezone UTC.
    
    Args:
        dt: Datetime a formatar
    
    Returns:
        String ISO8601 (ex: "2026-04-23T14:30:00Z") ou None
    """
    if dt is None:
        return None
    
    if dt.tzinfo is None:
        # Se não tem tzinfo, assume UTC
        return dt.isoformat() + "Z"
    
    return dt.isoformat()


def format_percentage(value: Decimal | float | None, decimals: int = 2) -> str | None:
    """
    Formata percentuais (0-1) como string com N casas decimais.
    
    Args:
        value: Valor entre 0 e 1
        decimals: Casas decimais
    
    Returns:
        String formatada (ex: "95.50" para 95.5%)
    """
    if value is None:
        return None
    
    v = float(value) * 100
    return f"{v:.{decimals}f}"


class MoneyField:
    """Pydantic field para serializar Decimal como string formatada."""
    
    @staticmethod
    def serialize(v: Decimal | float | None) -> str | None:
        return format_currency(v)


class DateTimeField:
    """Pydantic field para serializar datetime como ISO8601."""
    
    @staticmethod
    def serialize(v: datetime | None) -> str | None:
        return format_datetime_iso(v)
