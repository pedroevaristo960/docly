from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool
import socket

from app.core.config import get_settings

settings = get_settings()


def _to_asyncpg_url(url: str) -> str:
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return url


def _normalize_database_url(url: str) -> str:
    """Ensure credentials are properly URL-encoded for SQLAlchemy/asyncpg."""
    try:
        return make_url(url).render_as_string(hide_password=False)
    except Exception:
        return url


def _resolve_database_url() -> str:
    primary_url = _normalize_database_url(settings.DATABASE_URL)
    fallback_url = _normalize_database_url(settings.DIRECT_URL) if settings.DIRECT_URL else None

    # Prefer DIRECT_URL when present (Supabase pooler / IPv4-friendly endpoint).
    if fallback_url:
        return _normalize_database_url(_to_asyncpg_url(fallback_url))

    try:
        parsed = make_url(primary_url)
        host = parsed.host
        if not host or not host.endswith(".supabase.co"):
            return primary_url

        infos = socket.getaddrinfo(host, None)
        has_ipv4 = any(info[0] == socket.AF_INET for info in infos)
        has_ipv6 = any(info[0] == socket.AF_INET6 for info in infos)

        # Supabase direct host can be IPv6-only; fallback to pooler URL when local network has no IPv6 route.
        if has_ipv6 and not has_ipv4:
            return _normalize_database_url(_to_asyncpg_url(fallback_url))
    except Exception:
        return primary_url

    return primary_url


database_url = _resolve_database_url()

# 🎯 Config dinâmica do engine
engine_kwargs = {}

# Em testes: desativa pool (evita conflitos)
if settings.is_test:
    engine_kwargs["poolclass"] = NullPool

engine = create_async_engine(
    database_url,
    echo=settings.DEBUG,        # 🔥 log automático em dev
    pool_pre_ping=True,
    pool_recycle=300,
    **engine_kwargs
)

# 🧵 Session factory
SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False
)


# 🔌 Dependency do FastAPI
async def get_db() -> AsyncSession:
    async with SessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise