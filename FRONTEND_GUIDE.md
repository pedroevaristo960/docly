# 📚 Guia Completo - Integração Frontend com Docly API

**API Base:** `https://docly-xy7f.onrender.com`  
**Versão:** 1.0.0  
**Data:** 23 de Abril de 2026

---

## 🔐 Seção 1: Autenticação

A API usa **JWT (JSON Web Tokens)** com Bcrypt para segurança. Todos os endpoints protegidos exigem o header `Authorization`.

### 1.1 - Login

```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response (200 OK):**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**JavaScript Example:**

```javascript
async function login(email, password) {
  const response = await fetch('http://localhost:8000/api/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });

  if (!response.ok) throw new Error('Login failed');
  const data = await response.json();

  // Guardar token no localStorage
  localStorage.setItem('token', data.access_token);
  return data;
}
```

### 1.2 - Usar Token em Requisições

Todos os endpoints protegidos exigem:

```javascript
const headers = {
  Authorization: `Bearer ${localStorage.getItem('token')}`,
  'Content-Type': 'application/json'
};
```

**cURL Example:**

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/users
```

---

## 👥 Seção 2: Gestão de Utilizadores

### 2.1 - Criar Utilizador (Admin only)

```http
POST /api/user/register
Content-Type: application/json
Authorization: Bearer {token}

{
  "name": "João Silva",
  "email": "joao@exemplo.com",
  "password": "senha_segura",
  "role": "member"
}
```

**Response (201 Created):**

```json
{
  "id": 1,
  "name": "João Silva",
  "email": "joao@exemplo.com",
  "role": "member",
  "company_id": null,
  "created_at": "2026-04-23T10:30:00Z",
  "updated_at": "2026-04-23T10:30:00Z"
}
```

**Validações:**

- `email`: Deve ser válido e único
- `password`: Mínimo 8 caracteres
- `role`: "admin" ou "member"

### 2.2 - Listar Utilizadores (Admin only)

```http
GET /api/users
Authorization: Bearer {token}
```

**Response (200 OK):**

```json
[
  {
    "id": 1,
    "name": "João Silva",
    "email": "joao@exemplo.com",
    "role": "member",
    "company_id": 1,
    "created_at": "2026-04-23T10:30:00Z",
    "updated_at": "2026-04-23T10:30:00Z"
  }
]
```

### 2.3 - Obter Utilizador

```http
GET /api/user/{user_id}
Authorization: Bearer {token}
```

### 2.4 - Atualizar Utilizador

```http
PUT /api/user/{user_id}
Content-Type: application/json
Authorization: Bearer {token}

{
  "name": "João Silva Updated",
  "email": "joao.updated@exemplo.com"
}
```

### 2.5 - Eliminar Utilizador (Admin only)

```http
DELETE /api/user/{user_id}
Authorization: Bearer {token}
```

---

## 🏢 Seção 3: Empresas

### 3.1 - Criar Empresa

```http
POST /api/companies
Content-Type: application/json
Authorization: Bearer {token}

{
  "name": "Acme Corporation",
  "tax_id": "123456789"
}
```

**Response:**

```json
{
  "id": 1,
  "name": "Acme Corporation",
  "tax_id": "123456789",
  "plan": "free",
  "subscription_status": "active",
  "created_at": "2026-04-23T10:30:00Z"
}
```

### 3.2 - Listar Empresas

```http
GET /api/companies
Authorization: Bearer {token}
```

### 3.3 - Obter Empresa

```http
GET /api/companies/{company_id}
Authorization: Bearer {token}
```

---

## 📄 Seção 4: Documentos

### 4.1 - Upload de Documento

```http
POST /api/documents
Content-Type: multipart/form-data
Authorization: Bearer {token}

file: <file>
company_id: 1
```

**Response (201 Created):**

```json
{
  "id": 123,
  "company_id": 1,
  "filename": "fatura_abril.pdf",
  "file_type": "application/pdf",
  "storage_path": "/uploads/documents/123/fatura_abril.pdf",
  "status": "pending",
  "created_at": "2026-04-23T10:30:00Z",
  "updated_at": "2026-04-23T10:30:00Z"
}
```

**JavaScript Example:**

```javascript
async function uploadDocument(file, companyId) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('company_id', companyId);

  const response = await fetch('http://localhost:8000/api/documents', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${localStorage.getItem('token')}`
    },
    body: formData
  });

  return await response.json();
}
```

### 4.2 - Listar Documentos

```http
GET /api/documents?company_id=1&status=completed
Authorization: Bearer {token}
```

---

## 🤖 Seção 5: Extração com IA

### 5.1 - Processar Documento com IA

```http
POST /api/ai-extractions/process
Content-Type: application/json
Authorization: Bearer {token}

{
  "document_id": 123,
  "ocr_text": "Fornecedor: Company ABC\nData: 01/04/2026\nTotal: 1250.50",
  "doc_type": "invoice",
  "model_type": "qwen",
  "image_url": "https://..."
}
```

**Response (201 Created):**

```json
{
  "id": 456,
  "document_id": 123,
  "raw_text": "Fornecedor: Company ABC...",
  "structured_json": {
    "supplier_name": "Company ABC",
    "invoice_number": "INV-001",
    "issue_date": "2026-04-01",
    "total": "1250.50"
  },
  "model_used": "qwen",
  "confidence": 0.95,
  "created_at": "2026-04-23T10:35:00Z"
}
```

---

## 💰 Seção 6: Faturas

### 6.1 - Criar Fatura

```http
POST /api/invoices
Content-Type: application/json
Authorization: Bearer {token}

{
  "company_id": 1,
  "document_id": 123,
  "supplier_name": "Fornecedor XYZ",
  "supplier_tax_id": "987654321",
  "invoice_number": "FAT-2026-001",
  "currency": "USD",
  "subtotal": 1000.00,
  "tax": 200.00,
  "discount": 50.00,
  "total": 1150.00,
  "issue_date": "2026-04-01T00:00:00Z",
  "due_date": "2026-05-01T00:00:00Z",
  "status": "processed",
  "is_verified": true
}
```

**Response (201 Created):**

```json
{
  "id": 789,
  "company_id": 1,
  "document_id": 123,
  "supplier_name": "Fornecedor XYZ",
  "supplier_tax_id": "987654321",
  "invoice_number": "FAT-2026-001",
  "currency": "USD",
  "subtotal": "1000.00",
  "tax": "200.00",
  "discount": "50.00",
  "total": "1150.00",
  "issue_date": "2026-04-01T00:00:00Z",
  "due_date": "2026-05-01T00:00:00Z",
  "status": "processed",
  "is_verified": true,
  "created_at": "2026-04-23T10:40:00Z",
  "updated_at": "2026-04-23T10:40:00Z"
}
```

### 6.2 - Listar Faturas com Filtros

```http
GET /api/invoices?company_id=1&status=processed&date_from=2026-01-01&date_to=2026-12-31&min_total=100&max_total=5000&page=1&limit=50
Authorization: Bearer {token}
```

**Query Parameters:**
| Parâmetro | Tipo | Descrição |
|---|---|---|
| `company_id` | int | Filtrar por empresa |
| `status` | string | uploaded, ocr_done, ai_done, processed, failed, needs_review |
| `date_from` | ISO datetime | Data inicial (issue_date) |
| `date_to` | ISO datetime | Data final (issue_date) |
| `min_total` | float | Valor mínimo |
| `max_total` | float | Valor máximo |
| `page` | int | Número da página (≥1) |
| `limit` | int | Itens por página (1-500) |

**Response:**

```json
[
  {
    "id": 789,
    "company_id": 1,
    "supplier_name": "Fornecedor XYZ",
    "total": "1150.00",
    "status": "processed",
    "created_at": "2026-04-23T10:40:00Z",
    ...
  }
]
```

### 6.3 - Obter Fatura Individual

```http
GET /api/invoices/{invoice_id}
Authorization: Bearer {token}
```

### 6.4 - Atualizar Fatura

```http
PUT /api/invoices/{invoice_id}
Content-Type: application/json
Authorization: Bearer {token}

{
  "status": "verified",
  "is_verified": true
}
```

### 6.5 - Eliminar Fatura

```http
DELETE /api/invoices/{invoice_id}
Authorization: Bearer {token}
```

---

## 📥 Seção 7: Exportação de Faturas

### 7.1 - Exportar Fatura Individual em PDF

```http
GET /api/invoices/{invoice_id}/export/pdf
Authorization: Bearer {token}
```

**Response:** Download PDF  
**Headers:** `Content-Disposition: attachment; filename=fatura_789.pdf`

### 7.2 - Exportar Fatura Individual em Excel

```http
GET /api/invoices/{invoice_id}/export/excel
Authorization: Bearer {token}
```

**Response:** Download .xlsx  
**Headers:** `Content-Disposition: attachment; filename=fatura_789.xlsx`

### 7.3 - Exportar Múltiplas Faturas

```http
POST /api/invoices/export/bulk?format=excel&ids=789,790,791
Authorization: Bearer {token}
```

**Query Parameters:**

- `format`: "excel" ou "pdf"
- `ids`: IDs separadas por vírgula (ex: 1,2,3)

**Response:** Download arquivo exportado

### 7.4 - Exportar Todas as Faturas de uma Empresa

```http
GET /api/invoices/company/{company_id}/export/pdf
Authorization: Bearer {token}
```

**Response:** Download PDF com todas as faturas da empresa

---

## 📊 Seção 8: Itens de Fatura

### 8.1 - Adicionar Item a Fatura

```http
POST /api/invoice-items
Content-Type: application/json
Authorization: Bearer {token}

{
  "invoice_id": 789,
  "description": "Produto A",
  "quantity": 5,
  "unit_price": 100.00,
  "category": "produtos"
}
```

**Response:**

```json
{
  "id": 1,
  "invoice_id": 789,
  "description": "Produto A",
  "quantity": "5.00",
  "unit_price": "100.00",
  "total": "500.00",
  "category": "produtos"
}
```

### 8.2 - Listar Itens de Fatura

```http
GET /api/invoice-items?invoice_id=789
Authorization: Bearer {token}
```

---

## 🔍 Seção 9: Códigos de Erro

| Código | Descrição             | Solução                                         |
| ------ | --------------------- | ----------------------------------------------- |
| 400    | Bad Request           | Verifique o payload enviado                     |
| 401    | Unauthorized          | Token expirado ou ausente, faça login novamente |
| 403    | Forbidden             | Sem permissão para esta ação (requer admin)     |
| 404    | Not Found             | Recurso não encontrado                          |
| 422    | Unprocessable Entity  | Dados inválidos (validações falharam)           |
| 500    | Internal Server Error | Erro no servidor                                |

**Exemplo de Erro:**

```json
{ "detail": "Email ou senha incorretos" }
```

---

## 🎯 Fluxo Completo: Upload → OCR → IA → Export

### Passo 1: Login

```javascript
const { access_token } = await login('user@example.com', 'password123');
const headers = { Authorization: `Bearer ${access_token}` };
```

### Passo 2: Upload Documento

```javascript
const doc = await uploadDocument(pdfFile, 1); // company_id = 1
console.log(doc.id); // document_id = 123
```

### Passo 3: Enviar para OCR (Backend processa)

```javascript
// Backend aguarda OCR completar...
```

### Passo 4: Processar com IA

```javascript
const extraction = await fetch('/api/ai-extractions/process', {
  method: 'POST',
  headers,
  body: JSON.stringify({
    document_id: 123,
    ocr_text: ocrResult,
    doc_type: 'invoice',
    model_type: 'qwen'
  })
});
```

### Passo 5: Criar Fatura

```javascript
const invoice = await fetch('/api/invoices', {
  method: 'POST',
  headers,
  body: JSON.stringify({
    company_id: 1,
    document_id: 123,
    supplier_name: '...',
    total: 1150.0,
    status: 'processed'
  })
});
```

### Passo 6: Exportar

```javascript
// PDF
window.location.href = `/api/invoices/${invoice.id}/export/pdf?token=${access_token}`;

// Excel
window.location.href = `/api/invoices/${invoice.id}/export/excel?token=${access_token}`;
```

---

## 🚨 Best Practices

### Segurança

- ✅ Guarde o token em `httpOnly` cookie (não localStorage se possível)
- ✅ Envie o token apenas em HTTPS em produção
- ✅ Implemente refresh token para sessões longas

### Performance

- ✅ Use paginação (limit=50 é sensato)
- ✅ Cache faturas localmente após download
- ✅ Implemente lazy loading em listas longas

### Tratamento de Erros

- ✅ Sempre verificar `response.ok`
- ✅ Implementar retry com backoff exponencial
- ✅ Mostrar mensagens de erro amigáveis ao utilizador

---

## 📞 Suporte

**Status da API:** `GET http://localhost:8000/`  
**Documentação Interativa:** `http://localhost:8000/docs` (Swagger UI)  
**Versão:** 1.0.0
