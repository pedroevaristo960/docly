from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)
from sqlalchemy.pool import NullPool

from app.core.config import get_settings

settings = get_settings()

# 🎯 Config dinâmica do engine
engine_kwargs = {}

# Em testes: desativa pool (evita conflitos)
if settings.is_test:
    engine_kwargs["poolclass"] = NullPool

engine = create_async_engine(
    settings.DATABASE_URL,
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