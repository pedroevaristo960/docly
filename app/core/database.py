from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings

settings = get_settings()


def to_async_url(url: str) -> str:
    """Converte URLs `postgres://` / `postgresql://` para o driver asyncpg."""
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+asyncpg://" + url[len(prefix):]
    return url


# DIRECT_URL tem prioridade quando existe (ex.: endpoint IPv4 da Supabase).
database_url = to_async_url(settings.DIRECT_URL or settings.DATABASE_URL)

engine_kwargs: dict = {"echo": settings.SQL_ECHO}
if settings.is_test:
    engine_kwargs["poolclass"] = NullPool
else:
    engine_kwargs.update(pool_pre_ping=True, pool_recycle=300)

engine = create_async_engine(database_url, **engine_kwargs)

SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autoflush=False,
    expire_on_commit=False,
)


async def get_db() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
