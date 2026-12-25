# Deploy no Render

**Build command:** `pip install -r requirements.txt && alembic upgrade head`

**Start command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

**Health check path:** `/health` (confirma também a ligação à base de dados)

## Variáveis de ambiente

| Variável | Valor |
|---|---|
| `DATABASE_URL` | Ligação PostgreSQL |
| `DIRECT_URL` | Opcional; se existir, tem prioridade |
| `SECRET_KEY` | Aleatória, 32 caracteres ou mais |
| `ENV` | `production` |
| `OPENAI_API_KEY` | Necessária para a extração |
| `CORS_ORIGINS` | URL do frontend, ex.: `https://app.exemplo.com` |
| `STORAGE_PATH` | Pasta num disco persistente, ex.: `/var/data/docly` |

## Ficheiros carregados

O disco normal do Render é apagado a cada deploy ou reinício. Sem um **Persistent Disk** montado em `STORAGE_PATH`, os documentos carregados perdem-se (as faturas já extraídas ficam na base de dados).

## Primeiro acesso

Na Shell do serviço, ou localmente com o `DATABASE_URL` de produção:

```bash
python -m scripts.create_superadmin --name "Ana" --email ana@empresa.com
```

## Ao atualizar a partir da versão 2.1

Até à 2.1 o registo era público e aceitava `role: superadmin`. Confirma que não há contas indevidas:

```sql
SELECT id, name, email, role, company_id, created_at FROM users WHERE role IN ('superadmin', 'admin') ORDER BY created_at;
```

Apaga as que não reconheceres e muda a `SECRET_KEY`, o que invalida todos os tokens já emitidos.

## Problemas comuns

- **`Network is unreachable` nas migrações:** o host direto da Supabase só tem IPv6. Usa o URL do *pooler*.
- **503 `AI_NOT_CONFIGURED`:** falta a `OPENAI_API_KEY` ou é inválida.
- **429 `AI_QUOTA_EXCEEDED`:** quota ou faturação da conta OpenAI.
