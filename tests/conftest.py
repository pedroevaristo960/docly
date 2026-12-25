import asyncio
import os
import tempfile
from pathlib import Path

# Tem de acontecer antes de importar a app. Sobrepõe-se a qualquer .env local,
# para os testes nunca tocarem na base de dados real nem na OpenAI.
_tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
_root = Path(_tmp.name)
os.environ.update(
    ENV="test",
    # TEST_DATABASE_URL permite correr em PostgreSQL. ATENÇÃO: as tabelas são apagadas a cada teste.
    DATABASE_URL=os.getenv("TEST_DATABASE_URL") or f"sqlite+aiosqlite:///{(_root / 'test.db').as_posix()}",
    DIRECT_URL="",
    SECRET_KEY="test-secret-key-with-more-than-32-characters",
    STORAGE_PATH=str(_root / "storage"),
    MAX_UPLOAD_MB="1",
    OPENAI_API_KEY="",
    HF_TOKEN="",
    CORS_ORIGINS="https://app.example.com",
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from passlib.hash import bcrypt  # noqa: E402
from sqlalchemy import event  # noqa: E402

from app.core import security  # noqa: E402
from app.core.config import get_settings  # noqa: E402
from app.core.database import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models.base import Base  # noqa: E402
from app.models.company import Company  # noqa: E402
from app.models.user import User  # noqa: E402

PASSWORD = "password123"
PASSWORD_HASH = bcrypt.using(rounds=4).hash(PASSWORD)
PDF = b"%PDF-1.4 conteudo de teste"


@event.listens_for(engine.sync_engine, "connect")
def _enable_foreign_keys(connection, _):
    if engine.dialect.name == "sqlite":
        connection.execute("PRAGMA foreign_keys=ON")


async def _reset():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    async with SessionLocal() as db:
        # Um flush por registo: os ids são sequenciais (empresas 1-2, utilizadores 1-5).
        for name in ("Alfa", "Beta"):
            db.add(Company(name=name))
            await db.flush()
        for name, role, company_id in [
            ("root", "superadmin", None),
            ("admin1", "admin", 1),
            ("member1", "member", 1),
            ("admin2", "admin", 2),
            ("orphan", "member", None),
        ]:
            db.add(
                User(
                    name=name, email=f"{name}@example.com", password=PASSWORD_HASH,
                    role=role, company_id=company_id,
                )
            )
            await db.flush()
        await db.commit()


class Api:
    """Cliente HTTP autenticado como um dos utilizadores de teste."""

    def __init__(self, http: TestClient, user_id: int):
        self.http = http
        self.headers = {"Authorization": f"Bearer {security.create_access_token({'sub': str(user_id)})}"}

    def __getattr__(self, method):
        return lambda url, **kw: getattr(self.http, method)(url, headers=self.headers, **kw)

    def upload(self, content=PDF, name="fatura.pdf", **data):
        return self.post("/api/documents/upload", files={"file": (name, content)}, data=data)

    def invoice(self, **fields):
        document_id = self.upload().json()["data"]["id"]
        response = self.post("/api/invoices", json={"document_id": document_id, "total": 100, **fields})
        assert response.status_code == 201, response.text
        return response.json()["data"]


@pytest.fixture
def http():
    asyncio.run(_reset())
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


@pytest.fixture
def root(http):
    return Api(http, 1)


@pytest.fixture
def admin(http):
    return Api(http, 2)


@pytest.fixture
def member(http):
    return Api(http, 3)


@pytest.fixture
def other(http):
    """Admin de outra empresa."""
    return Api(http, 4)


@pytest.fixture
def orphan(http):
    """Utilizador sem empresa."""
    return Api(http, 5)


@pytest.fixture
def ai_key(monkeypatch):
    monkeypatch.setattr(get_settings(), "OPENAI_API_KEY", "sk-test")
