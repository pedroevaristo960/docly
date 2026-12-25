# Docly API

Backend para gestão de documentos e extração de faturas com IA: carregas um PDF ou imagem e obténs a fatura estruturada, pronta a rever e exportar.

FastAPI, PostgreSQL (SQLAlchemy 2 assíncrono), Alembic, OpenAI, JWT.

> **Software proprietário.** Copyright © 2026 Pedro Tchandjangombe. Todos os direitos reservados. O fork só é permitido para preparar contribuições; qualquer outro uso exige autorização escrita. Ver [Licença](#licença).

## Documentação

| Documento | Conteúdo |
|---|---|
| [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) | Guia de integração |
| [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) | Como o código está organizado |
| [RENDER_DEPLOYMENT_GUIDE.md](./RENDER_DEPLOYMENT_GUIDE.md) | Deploy |
| [CONTRIBUTING.md](./CONTRIBUTING.md) | Como contribuir |
| [SECURITY.md](./SECURITY.md) | Comunicar falhas de segurança |
| [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md) | Regras de convivência |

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

## Licença

O Docly pertence a Pedro Tchandjangombe e **não é open source**. O texto que vale é o do ficheiro [LICENSE](./LICENSE); em resumo:

| Podes | Precisas de autorização escrita para |
|---|---|
| Ler e estudar o código | Usar em produção ou comercialmente |
| Fazer fork no GitHub para contribuir | Vender, redistribuir ou oferecer como serviço |
| Executar localmente para desenvolver e testar | Criar um produto concorrente ou treinar IA |

Quem faz fork tem de manter a licença e a autoria e identificar o projeto original. As contribuições passam a pertencer ao proprietário, nos termos do [CLA](./CLA.md). As dependências mantêm as suas licenças: [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md).

Para uma licença comercial, contacta [@pedroevaristo960](https://github.com/pedroevaristo960).
