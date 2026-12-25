# Docly API

Backend para gestão de documentos e extração de faturas com IA: carregas um PDF ou imagem e obténs a fatura estruturada, pronta a rever e exportar.

Guia de integração: [API_DOCUMENTATION.md](./API_DOCUMENTATION.md). Deploy: [RENDER_DEPLOYMENT_GUIDE.md](./RENDER_DEPLOYMENT_GUIDE.md).

FastAPI, PostgreSQL (SQLAlchemy 2 assíncrono), Alembic, OpenAI, JWT.

## Começar

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # preenche DATABASE_URL, SECRET_KEY e OPENAI_API_KEY
alembic upgrade head
python -m scripts.create_superadmin --name "Ana" --email ana@empresa.com
uvicorn app.main:app --reload
```

Abre `http://localhost:8000/docs`, carrega em **Authorize** e entra com essa conta. Depois cria uma empresa e os respetivos utilizadores.

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

Usam SQLite temporário e não contactam a OpenAI. Para correr em PostgreSQL define `TEST_DATABASE_URL` com uma base **descartável**: as tabelas são apagadas a cada teste.

## Estrutura

```
app/
  core/          configuração, base de dados, segurança, permissões, erros, ficheiros
  models/        tabelas
  schemas/       validação e formato das respostas
  repositories/  acesso a dados
  services/      regras de negócio (CRUDService é a base comum); ai/ fala com os modelos
  routes/        endpoints
alembic/         migrações
scripts/         create_superadmin; manual/ tem scripts antigos de experimentação
tests/
```

O isolamento entre empresas está em `app/core/permissions.py`. Ao criar um recurso novo, usa `service.get_for_user(...)` nas rotas em vez de `get_by_id`.
