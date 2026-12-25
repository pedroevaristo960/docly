# Docly API: guia de integração

Versão 2.2.0. A referência completa e interativa está em `/docs` (Swagger): carrega em **Authorize** e entra com email e password.

- Produção: `https://docly-xy7f.onrender.com`
- Local: `http://localhost:8000`

## O essencial em 4 pedidos

```bash
API=http://localhost:8000

# 1. Entrar
curl -X POST $API/api/auth/login -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password123"}'

# 2. Carregar o ficheiro (PDF, JPG, PNG, WebP ou GIF)
curl -X POST $API/api/documents/upload -H "Authorization: Bearer $TOKEN" -F "file=@fatura.pdf"

# 3. Processar com IA: cria a extração, a fatura e os itens
curl -X POST $API/api/documents/123/process -H "Authorization: Bearer $TOKEN"

# 4. Exportar
curl -OJ $API/api/invoices/789/export/pdf -H "Authorization: Bearer $TOKEN"
```

## Convenções

Todos os pedidos, exceto o login, `/`, `/health`, `/api/v1/analysis/health` e `/api/v1/models/*`, exigem `Authorization: Bearer <token>`.

**Sucesso**

```json
{ "success": true, "message": "Faturas listadas com sucesso", "data": [], "timestamp": "2026-04-24T10:30:00Z",
  "pagination": { "page": 1, "limit": 50, "total": 120, "pages": 3 } }
```

`pagination` só vem preenchido nas listagens. Todas aceitam `page` (a partir de 1) e `limit` (1 a 500, por omissão 50) e devolvem primeiro os registos mais recentes. Criar devolve `201`; apagar devolve `200` com `deleted_id`, `deleted_at` e `resource_type`.

Sem envelope: login, `/api/v1/*`, `/api/dashboard/top-suppliers` e `/api/dashboard/status-distribution`.

**Erro**

```json
{ "success": false, "message": "Dados inválidos", "detail": "Dados inválidos", "error_code": "VALIDATION_ERROR",
  "errors": { "email": "Field required" }, "timestamp": "2026-04-24T10:30:00Z" }
```

| Status | `error_code` | Significado |
|---|---|---|
| 400 | `BAD_REQUEST`, `UNSUPPORTED_FILE` | Pedido ou ficheiro inválido |
| 401 | `UNAUTHORIZED` | Token em falta, inválido ou expirado |
| 403 | `FORBIDDEN` | Sem permissão, ou recurso de outra empresa |
| 404 | `NOT_FOUND` | Não existe |
| 409 | `CONFLICT` | Email repetido, documento já processado, registo relacionado em falta |
| 413 | `PAYLOAD_TOO_LARGE` | Ficheiro acima de `MAX_UPLOAD_MB` |
| 422 | `VALIDATION_ERROR`, `AI_INVALID_RESPONSE` | Campos inválidos (ver `errors`) ou resposta inutilizável da IA |
| 429 | `AI_QUOTA_EXCEEDED` | Quota do fornecedor de IA esgotada |
| 502 | `AI_PROVIDER_ERROR` | Falha do fornecedor de IA |
| 503 | `AI_NOT_CONFIGURED` | Chave de IA em falta ou inválida |

## Papéis

| | `member` | `admin` | `superadmin` |
|---|---|---|---|
| Documentos, faturas, itens, OCR, extrações, dashboard, exportação | a sua empresa | a sua empresa | todas |
| Criar, listar e apagar utilizadores | não | a sua empresa | todos |
| Alterar dados da empresa | não | nome | tudo |
| Criar/apagar empresas, mudar plano, mover utilizadores | não | não | sim |

`company_id` é preenchido automaticamente; só o superadmin precisa de o indicar. Um utilizador sem empresa recebe `403` nos recursos de empresa.

## Autenticação

| Método | Rota | Descrição |
|---|---|---|
| POST | `/api/auth/login` | JSON `{email, password}` → `{access_token, token_type}` |
| POST | `/api/auth/token` | O mesmo por formulário (usado pelo Swagger) |
| GET | `/api/auth/me` | Utilizador autenticado |
| POST | `/api/auth/change-password` | `{current_password, new_password}` |

## Utilizadores

| Método | Rota | Quem |
|---|---|---|
| POST | `/api/users/register` | admin |
| GET | `/api/users` | admin |
| GET | `/api/users/{id}` | mesma empresa |
| PUT | `/api/users/{id}` | o próprio ou admin; `role` exige admin, `company_id` exige superadmin |
| DELETE | `/api/users/{id}` | admin |
| PATCH | `/api/users/{id}/assign-company/{company_id}` | superadmin |

```json
{ "name": "João Silva", "email": "joao@exemplo.com", "password": "password123", "role": "member" }
```

A password tem entre 8 e 72 caracteres.

## Empresas

| Método | Rota | Quem |
|---|---|---|
| POST, GET | `/api/companies` | superadmin |
| GET | `/api/companies/{id}` | a própria empresa |
| PUT | `/api/companies/{id}` | admin |
| POST | `/api/companies/{id}/plan` | superadmin |
| DELETE | `/api/companies/{id}` | superadmin; apaga também utilizadores, documentos e faturas |

Planos: `free`, `pro`, `business`. Subscrição: `active`, `canceled`, `past_due`, `trialing`, `incomplete`.

## Documentos

| Método | Rota | Descrição |
|---|---|---|
| POST | `/api/documents/upload` | `multipart/form-data` com `file` |
| POST | `/api/documents/{id}/process` | Extrai com IA e cria a fatura |
| GET | `/api/documents/{id}/file` | Descarrega o original |
| POST | `/api/documents` | Regista só metadados (ficheiro guardado fora da API) |
| GET | `/api/documents?status=completed` | Listar |
| GET, PUT, DELETE | `/api/documents/{id}` | Apagar dá `409` se houver fatura associada |

Estados: `pending`, `processing`, `completed`, `failed`.

```javascript
const form = new FormData();
form.append('file', input.files[0]);
const auth = { Authorization: `Bearer ${token}` }; // sem Content-Type: o browser trata disso

const doc = (await (await fetch(`${API}/api/documents/upload`, { method: 'POST', headers: auth, body: form })).json()).data;
const res = await fetch(`${API}/api/documents/${doc.id}/process`, { method: 'POST', headers: auth });
const body = await res.json();
if (!res.ok) throw new Error(body.message);

const { invoice, items, extraction, review_reasons } = body.data;
```

A fatura fica `processed`, ou `needs_review` se a confiança for baixa, os totais não baterem certo, faltar o total ou a moeda, ou a IA assinalar algo suspeito. Os motivos vêm em `review_reasons`.

Se falhar, o documento fica `failed` e podes repetir o pedido. Se o servidor for interrompido a meio e o documento ficar preso em `processing`, faz `PUT /api/documents/{id}` com `{"status": "pending"}`.

## Faturas

| Método | Rota |
|---|---|
| POST, GET | `/api/invoices` |
| GET, PUT, DELETE | `/api/invoices/{id}` |
| GET | `/api/invoices/{id}/items` |

Filtros: `status`, `date_from`, `date_to` (data de emissão), `min_total`, `max_total`, `company_id`.

```json
{ "document_id": 123, "supplier_name": "Fornecedor XYZ", "supplier_tax_id": "987654321",
  "invoice_number": "FAT-2026-001", "currency": "AOA", "subtotal": 1000, "tax": 200, "discount": 50,
  "total": 1150, "issue_date": "2026-04-01", "due_date": "2026-05-01", "status": "processed" }
```

Obrigatórios: `document_id` e `total`. Nas respostas, valores monetários são strings (`"1150.00"`), confianças são percentagens (`"95.50"`) e datas são ISO 8601 em UTC.

Estados: `uploaded`, `ocr_done`, `ai_done`, `processed`, `failed`, `needs_review`. A verificação humana é o campo `is_verified`, não um estado.

### Exportação

| Método | Rota |
|---|---|
| GET | `/api/invoices/{id}/export/{pdf\|excel}` |
| POST | `/api/invoices/export/bulk?ids=1,2,3&format=excel` |
| GET | `/api/invoices/company/{company_id}/export/{pdf\|excel}` |

O token vai sempre no header, por isso um link direto não funciona:

```javascript
const res = await fetch(`${API}/api/invoices/${id}/export/pdf`, { headers: auth });
const link = document.createElement('a');
link.href = URL.createObjectURL(await res.blob());
link.download = `fatura_${id}.pdf`;
link.click();
```

## Itens, OCR e extrações

`/api/invoice-items`, `/api/ocr-jobs` e `/api/ai-extractions` têm todos `POST`, `GET` (lista), e `GET`, `PUT`, `DELETE` em `/{id}`. As listas filtram por `invoice_id` (itens) ou `document_id` (OCR e extrações).

- Itens: `{invoice_id, description, quantity, unit_price}`. Sem `total`, é calculado.
- Tarefas de OCR: são só um registo de estado para um OCR externo; a API não executa OCR por si.
- `POST /api/ai-extractions/process`: `{document_id, ocr_text ou image_url, model_type}`. Guarda a extração sem criar fatura. `model_type`: `cost-optimized` (por omissão), `fast-model`, `accurate-model` ou `qwen` (exige `HF_TOKEN`).

## Dashboard

`GET /api/dashboard/` seguido de `summary`, `monthly-trend?year=2026`, `top-suppliers?limit=10`, `status-distribution` ou `full`.

`total_value` soma todas as moedas. Se a empresa usa mais do que uma, mostra `summary.totals_by_currency`.

## Análise sem gravar

Devolvem a análise sem criar nada na base de dados.

| Método | Rota | Corpo |
|---|---|---|
| POST | `/api/v1/analysis/analyze/text` | JSON `{texto, document_type}` |
| POST | `/api/v1/analysis/analyze/file` | formulário `file`, `document_type` |
| POST | `/api/v1/analysis/analyze/base64` | formulário `file_data`, `document_type` |
| GET | `/api/v1/analysis/health` | |
| POST | `/api/v1/models/select` | JSON `{ocr_quality, complexity, priority}`; apenas uma sugestão |

```json
{ "status": "success", "model": "gpt-4.1-mini", "document_type": "invoice", "file_type": "application/pdf",
  "tokens_used": { "input": 450, "output": 280, "total": 730 },
  "analysis": {
    "document_type": "invoice", "invoice_number": "INV-42", "issue_date": "2026-04-28", "due_date": null, "confidence": 0.95,
    "supplier": { "name": "TechParts Angola Lda", "tax_id": "5417892301" },
    "financial_summary": { "subtotal": 34650, "tax_amount": 4851, "discount": null, "total": 39501, "currency": "AOA" },
    "items": [{ "description": "Cabo HDMI", "quantity": 5, "unit_price": 1250, "total": 6250 }],
    "compliance": { "potential_fraud_flags": [], "recommendations": [] } } }
```

## O que mudou da 2.1 para a 2.2

- `POST /api/users/register` exige admin.
- Um utilizador não pode mudar o seu próprio `role` nem `company_id`; um admin não pode mudar o plano.
- Todas as listagens são paginadas (50 por omissão), incluindo utilizadores, empresas e documentos.
- Email repetido devolve `409` (antes `400`); valores inválidos em `status`, `plan` ou `role` devolvem `422` (antes `500`).
- Itens, OCR, extrações e exportações respeitam a empresa do utilizador.
- Sem chave de IA a API devolve `503`; antes gravava dados fictícios.
