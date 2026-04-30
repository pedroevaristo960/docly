# 🚀 Docly API

Backend profissional para gestão inteligente de documentos e extração de faturas usando IA.

## 📖 Documentação Completa

Para detalhes técnicos sobre todos os endpoints, payloads e exemplos de integração frontend, consulte o guia oficial:

👉 **[API_DOCUMENTATION.md](./API_DOCUMENTATION.md)**

---

## 🛠 Tecnologias

- **Framework:** FastAPI
- **Banco de Dados:** PostgreSQL (SQLAlchemy 2.0 Assíncrono)
- **Migrações:** Alembic
- **IA/OCR:** Gemini 1.5 Pro & Qwen2.5-VL
- **Segurança:** JWT + Bcrypt

---

## 🚀 Como Executar

### 1. Configuração do Ambiente

```bash
# Criar e ativar ambiente virtual
python -m venv venv
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

### 2. Variáveis de Ambiente

Crie um arquivo `.env` baseado no `.env.example`:

```ini
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/dbname
SECRET_KEY=sua_chave_secreta_aqui
GEMINI_API_KEY=sua_api_key_gemini
```

### 3. Iniciar Servidor

```bash
uvicorn app.main:app --reload
```

---

## 🏗 Estrutura do Projeto

- `app/routes/`: Endpoints da API
- `app/services/`: Lógica de negócio e serviços de IA
- `app/models/`: Modelos do banco de dados (SQLAlchemy)
- `app/schemas/`: Esquemas de validação (Pydantic)
- `app/core/`: Configurações centrais e segurança

---

## 🔗 Links Úteis

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`
- **Health Check:** `GET /`

---

**Versão:** 2.0.0 (Abril 2026)
