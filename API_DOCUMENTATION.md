# 📚 Guia Completo - Integração Frontend com Docly API

**API Base:** `https://docly-xy7f.onrender.com`  
**Versão:** 2.1.0 ✨ **PROFISSIONAL** - Multi-tenancy & Roles  
**Data:** 30 de Abril de 2026

---

## 📋 Seção 0: Mudanças Importantes (Versão 2.0)

### ⚠️ Breaking Changes

1. **DELETE agora retorna 200 OK (não mais 204 No Content)**
   - Antes: `204 No Content`
   - Agora: `200 OK` com `DeletedResponse` JSON
   - Ação necessária: Ajuste status code checks no frontend

2. **Todas as respostas CRUD (POST, PUT, DELETE) estão padronizadas**
   - POST: `CreatedResponse`
   - PUT: `UpdatedResponse`
   - DELETE: `DeletedResponse`
   - Todas incluem `timestamp` UTC

3. **Campo `text_id` adicionado ao Document**
   - Novo campo opcional para armazenar ID único do texto extraído
   - Será preenchido após processamento de IA/OCR

4. **Nomes de Rotas Padronizados (Plural)**
   - Todas as rotas agora usam o plural (ex: `/api/users` em vez de `/api/user`).

5. **Multi-tenancy Explícita & Isolamento**
   - Utilizadores sem papel `superadmin` estão restritos aos dados da sua própria `company_id`.
   - Filtros automáticos aplicados em todas as listagens.

6. **Hierarquia de Permissões (RBAC)**
   - `superadmin`: Acesso global total.
   - `admin`: Administrador de uma empresa específica.
   - `member`: Utilizador regular de uma empresa.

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

**Endpoint:** `POST /api/users/register`

---

### 2.2 - Obter Detalhes do Utilizador

**Endpoint:** `GET /api/users/{user_id}`

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Utilizador obtido com sucesso",
  "data": {
    "id": 1,
    "name": "João Silva",
    "email": "joao@empresa.com",
    "role": "admin",
    "company_id": 1
  },
  "timestamp": "2026-04-30T22:00:00Z"
}
```

---

### 2.3 - Listar Utilizadores

**Endpoint:** `GET /api/users`

*Note: Se fores `admin` de empresa, verás apenas utilizadores da tua empresa.*

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Utilizadores listados com sucesso",
  "data": [...],
  "timestamp": "2026-04-30T22:00:00Z"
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
  "plan": "free",
  "subscription_status": "incomplete"
}
```

**Response (201 Created):** ✨ Novo Formato

```json
{
  "success": true,
  "message": "Empresa criada com sucesso",
  "data": {
    "id": 1,
    "name": "Acme Corporation",
    "plan": "free",
    "subscription_status": "incomplete",
    "stripe_customer_id": null,
    "stripe_subscription_id": null,
    "created_at": "2026-04-24T10:30:00Z",
    "updated_at": "2026-04-24T10:30:00Z"
  },
  "timestamp": "2026-04-24T10:30:00Z"
}
```

### 3.2 - Atualizar Plano da Empresa ✨ NOVO

Endpoint especializado para atualizar o plano de subscrição e integração com Stripe.

```http
POST /api/companies/{company_id}/plan
Content-Type: application/json
Authorization: Bearer {token}

{
  "plan": "pro",
  "subscription_status": "active",
  "stripe_subscription_id": "sub_1234567890"
}
```

**Planos Válidos:** `free`, `pro`, `business`

**Response (200 OK):**

```json
{
  "success": true,
  "message": "Plano atualizado para 'pro' com sucesso",
  "data": {
    "id": 1,
    "name": "Acme Corporation",
    "plan": "pro",
    "subscription_status": "active",
    "stripe_subscription_id": "sub_1234567890",
    "updated_at": "2026-04-24T10:35:00Z"
  },
  "timestamp": "2026-04-24T10:35:00Z"
}
```

**JavaScript Example:**

```javascript
async function updateCompanyPlan(companyId, plan, status) {
  const response = await fetch(`http://localhost:8000/api/companies/${companyId}/plan`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${localStorage.getItem('token')}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      plan: plan,
      subscription_status: status
    })
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.message);
  }

  return await response.json();
}

// Uso
try {
  const result = await updateCompanyPlan(1, 'pro', 'active');
  console.log('Plano atualizado:', result.data);
} catch (error) {
  console.error('Erro:', error.message);
}
```

### 3.3 - Listar Empresas

```http
GET /api/companies
Authorization: Bearer {token}
```

### 3.4 - Obter Empresa

```http
GET /api/companies/{company_id}
Authorization: Bearer {token}
```

### 3.5 - Deletar Empresa ⚠️ Mudado para 200 OK

```http
DELETE /api/companies/{company_id}
Authorization: Bearer {token}
```

**Response (200 OK):** ✨ Novo Formato

```json
{
  "success": true,
  "message": "Empresa apagada com sucesso",
  "deleted_id": 1,
  "deleted_at": "2026-04-24T10:40:00Z",
  "resource_type": "company"
}
```

---

## 📄 Seção 4: Documentos

### 4.1 - Upload de Documento

```http
POST /api/documents
Content-Type: application/json
Authorization: Bearer {token}

{
  "company_id": 1,
  "uploaded_by_user_id": 2,
  "filename": "fatura_abril.pdf",
  "file_type": "application/pdf",
  "storage_path": "/uploads/documents/123/fatura_abril.pdf",
  "text_id": null,
  "status": "pending"
}
```

**Response (201 Created):** ✨ Novo Formato com `text_id`

```json
{
  "success": true,
  "message": "Documento criado com sucesso",
  "data": {
    "id": 123,
    "company_id": 1,
    "uploaded_by_user_id": 2,
    "filename": "fatura_abril.pdf",
    "file_type": "application/pdf",
    "storage_path": "/uploads/documents/123/fatura_abril.pdf",
    "text_id": null,
    "status": "pending",
    "created_at": "2026-04-24T10:30:00Z",
    "updated_at": "2026-04-24T10:30:00Z"
  },
  "timestamp": "2026-04-24T10:30:00Z"
}
```

**JavaScript Example:** ✨ Atualizado com novo formato

```javascript
async function uploadDocument(file, companyId, userId) {
  const response = await fetch('http://localhost:8000/api/documents', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${localStorage.getItem('token')}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      company_id: companyId,
      uploaded_by_user_id: userId,
      filename: file.name,
      file_type: file.type,
      storage_path: `/uploads/${file.name}`,
      status: 'pending'
    })
  });

  if (!response.ok) throw new Error('Upload failed');
  const result = await response.json();

  // Acesso aos dados agora está em result.data
  return result.data;
}
```

### 4.2 - Listar Documentos

```http
GET /api/documents?company_id=1&status=completed
Authorization: Bearer {token}
```

### 4.3 - Atualizar Documento (Para preencher `text_id` após processamento)

```http
PUT /api/documents/{document_id}
Content-Type: application/json
Authorization: Bearer {token}

{
  "text_id": "txt_xyz789",
  "status": "processing"
}
```

**Response (200 OK):**

```json
{
  "success": true,
  "message": "Documento atualizado com sucesso",
  "data": {
    "id": 123,
    "text_id": "txt_xyz789",
    "status": "processing",
    "updated_at": "2026-04-24T10:35:00Z"
  },
  "timestamp": "2026-04-24T10:35:00Z"
}
```

### 4.4 - Deletar Documento ⚠️ Mudado para 200 OK

```http
DELETE /api/documents/{document_id}
Authorization: Bearer {token}
```

**Response (200 OK):**

```json
{
  "success": true,
  "message": "Documento apagado com sucesso",
  "deleted_id": 123,
  "deleted_at": "2026-04-24T10:40:00Z",
  "resource_type": "document"
}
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

**Response (201 Created):** ✨ Novo Formato

```json
{
  "success": true,
  "message": "Documento processado e extração IA criada com sucesso",
  "data": {
    "id": 456,
    "document_id": 123,
    "raw_text": "Fornecedor: Company ABC...",
    "structured_json": {
      "supplier_name": "Company ABC",
      "invoice_number": "INV-001",
      "issue_date": "2026-04-01",
      "total": "1250.50"
    },
    "model_used": "qwen2.5-vl-7b-instruct",
    "confidence": 0.95,
    "created_at": "2026-04-24T10:35:00Z"
  },
  "timestamp": "2026-04-24T10:35:00Z"
}
```

**JavaScript Example:** ✨ Atualizado para Nova Resposta

```javascript
async function processDocumentWithAI(documentId, ocrText, docType) {
  const response = await fetch('http://localhost:8000/api/ai-extractions/process', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${localStorage.getItem('token')}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      document_id: documentId,
      ocr_text: ocrText,
      doc_type: docType,
      model_type: 'qwen'
    })
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.message);
  }

  const result = await response.json();

  // Agora acesso aos dados estruturados é via result.data
  return result.data.structured_json;
}

// Uso
try {
  const extracted = await processDocumentWithAI(123, ocrText, 'invoice');
  console.log('Dados extraídos:', extracted);
  console.log('Confiança:', extracted.confidence);
} catch (error) {
  console.error('Erro na extração:', error.message);

  // Mostrar loader ainda está ativo, então esconda-o aqui
  hideLoader();
}
```

### 5.2 - Deletar Extração ⚠️ Mudado para 200 OK

```http
DELETE /api/ai-extractions/{extraction_id}
Authorization: Bearer {token}
```

**Response (200 OK):**

```json
{
  "success": true,
  "message": "Extração IA apagada com sucesso",
  "deleted_id": 456,
  "deleted_at": "2026-04-24T10:40:00Z",
  "resource_type": "ai_extraction"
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

**Response (201 Created):** ✨ Novo Formato

```json
{
  "success": true,
  "message": "Fatura criada com sucesso",
  "data": {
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
    "created_at": "2026-04-24T10:40:00Z",
    "updated_at": "2026-04-24T10:40:00Z"
  },
  "timestamp": "2026-04-24T10:40:00Z"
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
    "created_at": "2026-04-24T10:40:00Z",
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

**Response (200 OK):** ✨ Novo Formato

```json
{
  "success": true,
  "message": "Fatura atualizada com sucesso",
  "data": {
    "id": 789,
    "status": "verified",
    "is_verified": true,
    "updated_at": "2026-04-24T10:45:00Z"
  },
  "timestamp": "2026-04-24T10:45:00Z"
}
```

### 6.5 - Eliminar Fatura ⚠️ Mudado para 200 OK

```http
DELETE /api/invoices/{invoice_id}
Authorization: Bearer {token}
```

**Response (200 OK):** ✨ Novo Formato

```json
{
  "success": true,
  "message": "Fatura apagada com sucesso",
  "deleted_id": 789,
  "deleted_at": "2026-04-24T10:50:00Z",
  "resource_type": "invoice"
}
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

**Response (201 Created):** ✨ Novo Formato

```json
{
  "success": true,
  "message": "Item de fatura criado com sucesso",
  "data": {
    "id": 1,
    "invoice_id": 789,
    "description": "Produto A",
    "quantity": "5.00",
    "unit_price": "100.00",
    "total": "500.00",
    "category": "produtos",
    "created_at": "2026-04-24T10:40:00Z"
  },
  "timestamp": "2026-04-24T10:40:00Z"
}
```

### 8.2 - Listar Itens de Fatura

```http
GET /api/invoice-items?invoice_id=789
Authorization: Bearer {token}
```

### 8.3 - Deletar Item de Fatura ⚠️ Mudado para 200 OK

```http
DELETE /api/invoice-items/{item_id}
Authorization: Bearer {token}
```

**Response (200 OK):**

```json
{
  "success": true,
  "message": "Item de fatura apagado com sucesso",
  "deleted_id": 1,
  "deleted_at": "2026-04-24T10:50:00Z",
  "resource_type": "invoice_item"
}
```

---

## 🔍 Seção 9: Códigos de Erro

| Código | Descrição             | Solução                                         |
| ------ | --------------------- | ----------------------------------------------- |
| 200    | OK                    | Operação bem-sucedida (GET, PUT, DELETE)        |
| 201    | Created               | Recurso criado com sucesso (POST)               |
| 400    | Bad Request           | Verifique o payload enviado                     |
| 401    | Unauthorized          | Token expirado ou ausente, faça login novamente |
| 403    | Forbidden             | Sem permissão para esta ação (requer admin)     |
| 404    | Not Found             | Recurso não encontrado                          |
| 422    | Unprocessable Entity  | Dados inválidos (validações falharam)           |
| 500    | Internal Server Error | Erro no servidor                                |

**Exemplo de Erro (Novo Formato):** ✨

```json
{
  "success": false,
  "message": "Email ou senha incorretos",
  "error_code": "AUTH_FAILED",
  "errors": {
    "email": "Credenciais inválidas"
  },
  "timestamp": "2026-04-24T10:50:00Z"
}
```

**Error Handling no Frontend (Recomendado):** ✨

```javascript
async function makeFetchRequest(url, options) {
  try {
    const response = await fetch(url, options);

    // Para DELETE, agora retorna 200 OK ao invés de 204
    const data = await response.json();

    if (!response.ok) {
      // Error response
      throw new Error(data.message || 'Erro desconhecido');
    }

    // Success response
    return data.data || data; // Dados estão em result.data para POST/PUT/DELETE
  } catch (error) {
    console.error('Request error:', error);
    throw error;
  }
}

// Uso
try {
  const result = await makeFetchRequest('/api/companies/1/plan', {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify({ plan: 'pro' })
  });

  console.log('Sucesso:', result); // result.data contém os dados atualizados
} catch (error) {
  console.error('Falha:', error.message); // Mensagem amigável
}
```

---

## 🎯 Fluxo Completo: Upload → OCR → IA → Export ✨ Atualizado

### Passo 1: Login

```javascript
async function login(email, password) {
  const response = await fetch('/api/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });

  if (!response.ok) throw new Error('Login failed');
  const data = await response.json();

  localStorage.setItem('token', data.access_token);
  return data;
}

const token = (await login('user@example.com', 'password123')).access_token;
const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };
```

### Passo 2: Upload Documento

```javascript
async function uploadDocument(payload) {
  const response = await fetch('/api/documents', {
    method: 'POST',
    headers,
    body: JSON.stringify(payload)
  });

  if (!response.ok) throw new Error('Upload failed');
  const result = await response.json();

  // Acesso aos dados via result.data (novo formato)
  return result.data; // Contém id, text_id, status, etc.
}

const doc = await uploadDocument({
  company_id: 1,
  uploaded_by_user_id: 1,
  filename: 'fatura.pdf',
  file_type: 'application/pdf',
  storage_path: '/uploads/fatura.pdf',
  status: 'pending'
});

console.log('Document ID:', doc.id); // 123
```

### Passo 3: Enviar para OCR (Backend processa)

```javascript
// Backend aguarda OCR completar...
// Quando pronto, vamos ao Passo 4
```

### Passo 4: Processar com IA

```javascript
async function processWithAI(documentId, ocrText) {
  const response = await fetch('/api/ai-extractions/process', {
    method: 'POST',
    headers,
    body: JSON.stringify({
      document_id: documentId,
      ocr_text: ocrText,
      doc_type: 'invoice',
      model_type: 'qwen'
    })
  });

  if (!response.ok) throw new Error('AI processing failed');
  const result = await response.json();

  // Acesso via result.data
  return result.data;
}

const extraction = await processWithAI(123, ocrTextFromOCR);
console.log('Structured data:', extraction.structured_json);
```

### Passo 5: Criar Fatura

```javascript
async function createInvoice(payload) {
  const response = await fetch('/api/invoices', {
    method: 'POST',
    headers,
    body: JSON.stringify(payload)
  });

  if (!response.ok) throw new Error('Invoice creation failed');
  const result = await response.json();

  return result.data;
}

const invoice = await createInvoice({
  company_id: 1,
  document_id: 123,
  supplier_name: extraction.structured_json.supplier_name,
  total: parseFloat(extraction.structured_json.total),
  currency: 'EUR',
  status: 'processed'
});

console.log('Invoice created:', invoice.id); // 789
```

### Passo 6: Atualizar Plano (se necessário) ✨ NOVO

```javascript
async function updateCompanyPlan(companyId, plan) {
  const response = await fetch(`/api/companies/${companyId}/plan`, {
    method: 'POST',
    headers,
    body: JSON.stringify({
      plan: plan,
      subscription_status: 'active'
    })
  });

  if (!response.ok) throw new Error('Plan update failed');
  const result = await response.json();

  return result.data;
}

const updated = await updateCompanyPlan(1, 'pro');
console.log('New plan:', updated.plan); // 'pro'
```

### Passo 7: Exportar

```javascript
// PDF
window.location.href = `/api/invoices/${invoice.id}/export/pdf?token=${token}`;

// Excel
window.location.href = `/api/invoices/${invoice.id}/export/excel?token=${token}`;
```

---

## � Seção 10: Análise com Gemini (Advanced Document Analysis) ✨ NOVO

Estes endpoints fornecem análise profissional de documentos usando Gemini 1.5 Pro com detecção de fraude e extração estruturada profissional.

### 10.1 - Analisar Texto

Processa texto puro (OCR ou transcrição) e retorna análise estruturada completa da fatura.

```http
POST /api/v1/analysis/analyze/text
Content-Type: application/json

{
  "texto": "Fornecedor: Google Ireland Limited\nData: 01/04/2026\nTotal: 1250.50 EUR\n...",
  "document_type": "invoice"
}
```

**Response (200 OK):** ✨ Resposta Profissional v2.0

```json
{
  "status": "success",
  "timestamp": "2026-04-24T10:40:00Z",
  "analysis": {
    "supplier": {
      "name": "Google Ireland Limited",
      "tax_id": "IE9700053D",
      "email": "contact@google.ie",
      "phone": "+353 1 436 1000",
      "address": "70 Sir John Rogerson's Quay, Dublin 2, Ireland",
      "confidence": 0.98
    },
    "dates": {
      "issue_date": "2026-04-01T00:00:00Z",
      "due_date": "2026-05-01T00:00:00Z",
      "payment_terms": "30 days",
      "confidence": 0.95
    },
    "financial_summary": {
      "currency": "EUR",
      "subtotal": "1000.00",
      "tax_amount": "200.00",
      "discount_amount": "50.00",
      "total": "1150.00",
      "tax_rate": 0.2,
      "confidence": 0.96
    },
    "items": [
      {
        "description": "Google Cloud Computing Services",
        "quantity": "1.00",
        "unit_price": "500.00",
        "total": "500.00",
        "category": "serviços",
        "tax_rate": 0.2,
        "confidence": 0.94
      }
    ],
    "quality_assessment": {
      "overall_score": 92,
      "completeness": 0.95,
      "consistency": 0.9,
      "format_compliance": 0.95,
      "issues": ["Minor: Missing purchase order number"]
    },
    "compliance": {
      "has_required_fields": true,
      "potential_fraud_flags": [],
      "missing_information": [],
      "suspicious_patterns": [],
      "recommendations": ["✅ All required fields present", "✅ No suspicious patterns detected"]
    },
    "document_summary": "Professional invoice from Google Ireland Limited dated 01/04/2026 for cloud computing services totaling EUR 1150.00",
    "raw_text": "Texto OCR completo aqui..."
  },
  "model": "gemini-1.5-pro",
  "file_type": "text",
  "processing_time_seconds": 2.34
}
```

**JavaScript Example:**

```javascript
async function analyzeText(ocrText) {
  const response = await fetch('http://localhost:8000/api/v1/analysis/analyze/text', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      texto: ocrText,
      document_type: 'invoice'
    })
  });

  if (!response.ok) throw new Error('Analysis failed');
  return await response.json();
}

const result = await analyzeText(ocrText);
console.log('Supplier:', result.analysis.supplier);
console.log('Total:', result.analysis.financial_summary.total);
```

### 10.2 - Analisar Arquivo (Multipart)

Upload de arquivo (PDF, imagem, Excel) para análise direta.

```http
POST /api/v1/analysis/analyze/file
Content-Type: multipart/form-data
Authorization: Bearer {token}

file: <arquivo PDF/imagem/Excel>
document_type: "invoice"
```

**Response (200 OK):** Igual a 10.1 (estrutura completa profissional v2.0)

**JavaScript Example:**

```javascript
async function analyzeFile(file) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('document_type', 'invoice');

  const response = await fetch('http://localhost:8000/api/v1/analysis/analyze/file', {
    method: 'POST',
    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
    body: formData
  });

  if (!response.ok) throw new Error('File analysis failed');
  return await response.json();
}

// Uso com input file
document.getElementById('fileInput').addEventListener('change', async (e) => {
  const result = await analyzeFile(e.target.files[0]);
  console.log('Análise completa:', result.analysis);
});
```

### 10.3 - Analisar Base64

Para análises client-side (sem upload), envie arquivo codificado em Base64.

```http
POST /api/v1/analysis/analyze/base64
Content-Type: application/json

{
  "file_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
  "mime_type": "image/png",
  "document_type": "invoice"
}
```

**Response (200 OK):** Igual a 10.1

**JavaScript Example:**

```javascript
function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result.split(',')[1]);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

async function analyzeBase64(file) {
  const base64 = await fileToBase64(file);
  const response = await fetch('http://localhost:8000/api/v1/analysis/analyze/base64', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      file_data: base64,
      mime_type: file.type,
      document_type: 'invoice'
    })
  });

  if (!response.ok) throw new Error('Base64 analysis failed');
  return await response.json();
}
```

### 10.4 - Verificar Health do Serviço de Análise

```http
GET /api/v1/analysis/health
```

**Response (200 OK):**

```json
{
  "service": "gemini-document-analyzer",
  "version": "2.0.0",
  "status": "operational",
  "model": "gemini-1.5-pro",
  "timestamp": "2026-04-24T10:40:00Z"
}
```

**JavaScript Example:**

```javascript
async function checkAnalysisHealth() {
  const response = await fetch('http://localhost:8000/api/v1/analysis/health');
  const health = await response.json();
  console.log(`Service: ${health.service} - Status: ${health.status}`);
  return health;
}
```

### 10.5 - Entender a Resposta de Análise (Response Schema v2.0)

**campos principais:**

| Campo                         | Tipo     | Descrição                                          |
| ----------------------------- | -------- | -------------------------------------------------- |
| `status`                      | string   | "success" ou "error"                               |
| `timestamp`                   | ISO 8601 | Momento do processamento (UTC)                     |
| `analysis`                    | object   | Dados estruturados extraídos                       |
| `analysis.supplier`           | object   | Informações do fornecedor (nome, NIF, email, etc)  |
| `analysis.dates`              | object   | Datas (emissão, vencimento, termos pagamento)      |
| `analysis.financial_summary`  | object   | Totais (moeda, subtotal, imposto, desconto, total) |
| `analysis.items`              | array    | Itens da fatura (descrição, qtd, preço, categoria) |
| `analysis.quality_assessment` | object   | Score qualidade (0-100) e completude               |
| `analysis.compliance`         | object   | Campos obrigatórios, sinais fraude, recomendações  |
| `model`                       | string   | "gemini-1.5-pro" (modelo usado)                    |
| `processing_time_seconds`     | float    | Tempo total processamento (segundos)               |

**Integração com criação de fatura:**

```javascript
async function processDocumentComplete(file) {
  // 1. Analisar com Gemini
  const analysis = await analyzeFile(file);

  // 2. Verificar qualidade
  if (analysis.analysis.quality_assessment.overall_score < 70) {
    alert('⚠️ Qualidade baixa, revise manualmente');
    return;
  }

  // 3. Verificar compliance/fraude
  if (analysis.analysis.compliance.potential_fraud_flags.length > 0) {
    alert(
      '🚨 Possível fraude detectada: ' +
        analysis.analysis.compliance.potential_fraud_flags.join(', ')
    );
    return;
  }

  // 4. Criar fatura com dados extraídos
  const invoiceData = {
    company_id: 1,
    supplier_name: analysis.analysis.supplier.name,
    supplier_tax_id: analysis.analysis.supplier.tax_id,
    currency: analysis.analysis.financial_summary.currency,
    subtotal: parseFloat(analysis.analysis.financial_summary.subtotal),
    tax: parseFloat(analysis.analysis.financial_summary.tax_amount),
    discount: parseFloat(analysis.analysis.financial_summary.discount_amount),
    total: parseFloat(analysis.analysis.financial_summary.total),
    issue_date: analysis.analysis.dates.issue_date,
    due_date: analysis.analysis.dates.due_date,
    status: 'processed',
    is_verified: analysis.analysis.quality_assessment.overall_score > 90
  };

  return await createInvoice(invoiceData);
}
```

---

## 📊 Seção 11: Dashboard & Analytics ✨ NOVO

Endpoints para obter estatísticas, tendências e resumos financeiros.

### 11.1 - Resumo Geral

```http
GET /api/dashboard/summary
Authorization: Bearer {token}
```

**Response (200 OK):**
```json
{
  "total_invoices": 150,
  "total_value": "125000.50",
  "processed_count": 120,
  "pending_count": 20,
  "failed_count": 10,
  "currency": "EUR"
}
```

### 11.2 - Tendência Mensal

```http
GET /api/dashboard/monthly-trend?year=2026
Authorization: Bearer {token}
```

### 11.3 - Top Fornecedores

```http
GET /api/dashboard/top-suppliers?limit=10
Authorization: Bearer {token}
```

### 11.4 - Dashboard Completo

```http
GET /api/dashboard/full
Authorization: Bearer {token}
```

---

## ⚙️ Seção 12: Tarefas de OCR (OCR Jobs)

Gerencie o processamento de OCR de documentos.

### 12.1 - Criar Tarefa de OCR

```http
POST /api/ocr-jobs
Content-Type: application/json
Authorization: Bearer {token}

{
  "document_id": 123,
  "status": "pending"
}
```

### 12.2 - Consultar Status do OCR

```http
GET /api/ocr-jobs/{job_id}
Authorization: Bearer {token}
```

---

## 🧠 Seção 13: Seleção Inteligente de Modelo (Model Router)

Endpoint para determinar qual o melhor modelo de IA para processar um documento específico.

### 13.1 - Selecionar Melhor Modelo

```http
POST /api/v1/models/select
Content-Type: application/json

{
  "ocr_quality": "medium",
  "complexity": "high",
  "priority": "accuracy"
}
```

**Opções de `priority`:** `accuracy`, `speed`, `cost`

**Response (200 OK):**
```json
{
  "selected_model": "gpt-4.1-mini",
  "reason": "Cost prioritized → GPT-4.1-mini is optimal",
  "confidence": 0.85
}
```

---

## 🤖 Seção 14: Análise de Documentos com IA (OpenAI GPT-4.1-mini)

Motor de extração financeira de alta precisão usando **GPT-4.1-mini** — o modelo mais eficiente em custo da OpenAI.

**Base Path:** `/api/v1/analysis`

### Configuração

Adicione ao `.env`:
```bash
OPENAI_API_KEY=sk-proj-SUA_CHAVE_AQUI
```

### 14.1 - Health Check

Verifica se o serviço está operacional.

```http
GET /api/v1/analysis/health
```

**Response (200 OK):**
```json
{
  "status": "ok",
  "service": "openai-document-analyzer",
  "model": "gpt-4.1-mini"
}
```

---

### 14.2 - Analisar Texto (OCR)

Analisa texto puro extraído de um documento (via OCR ou digitação).

```http
POST /api/v1/analysis/analyze/text
Content-Type: application/json
Authorization: Bearer {token}

{
  "texto": "FATURA Nº INV-2026-0042\nData: 28/04/2026\nFornecedor: TechParts Angola Lda\nNIF: 5417892301\n\nDescrição                  Qtd    Preço Unit.    Total\n--------------------------------------------------\nCabo HDMI 2.1 Premium       5      1.250,00 AOA   6.250,00 AOA\nAdaptador USB-C Multiport    3      3.800,00 AOA  11.400,00 AOA\nTeclado Mecânico RGB         2      8.500,00 AOA  17.000,00 AOA\n\nSubtotal:  34.650,00 AOA\nIVA (14%):  4.851,00 AOA\nTotal:     39.501,00 AOA",
  "document_type": "invoice"
}
```

**JavaScript Example:**

```javascript
async function analyzeText(texto) {
  const response = await fetch('/api/v1/analysis/analyze/text', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${localStorage.getItem('token')}`
    },
    body: JSON.stringify({ texto, document_type: 'invoice' })
  });

  if (!response.ok) throw new Error('Análise falhou');
  return await response.json();
}
```

---

### 14.3 - Analisar Ficheiro (Upload de Imagem)

Envia uma imagem diretamente para análise via GPT-4.1-mini Vision.

**Formatos suportados:** JPG, PNG, WebP, GIF

```bash
curl -X POST /api/v1/analysis/analyze/file \
  -H "Authorization: Bearer TOKEN" \
  -F "file=@fatura.png" \
  -F "document_type=invoice"
```

**JavaScript Example (FormData):**

```javascript
async function analyzeFile(fileInput) {
  const formData = new FormData();
  formData.append('file', fileInput.files[0]);
  formData.append('document_type', 'invoice');

  const response = await fetch('/api/v1/analysis/analyze/file', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${localStorage.getItem('token')}`
    },
    body: formData  // NÃO definir Content-Type, o browser faz automaticamente
  });

  if (!response.ok) throw new Error('Análise falhou');
  return await response.json();
}
```

---

### 14.4 - Analisar Base64

Envia uma imagem codificada em Base64 para análise. Útil para integrações mobile ou quando o ficheiro já está em memória.

```bash
curl -X POST /api/v1/analysis/analyze/base64 \
  -H "Authorization: Bearer TOKEN" \
  -F "file_data=BASE64_STRING_AQUI" \
  -F "mime_type=image/png" \
  -F "document_type=invoice"
```

---

### 14.5 - Resposta Padrão da Análise

Todos os endpoints de análise retornam o mesmo formato:

```json
{
  "status": "success",
  "timestamp": "2026-04-30T23:42:00Z",
  "analysis": {
    "document_type": "invoice",
    "supplier": {
      "name": "TechParts Angola Lda",
      "tax_id": "5417892301"
    },
    "financial_summary": {
      "subtotal": 34650.00,
      "tax_amount": 4851.00,
      "discount": null,
      "total": 39501.00,
      "currency": "AOA"
    },
    "items": [
      {
        "description": "Cabo HDMI 2.1 Premium",
        "quantity": 5,
        "unit_price": 1250.00,
        "total": 6250.00
      },
      {
        "description": "Adaptador USB-C Multiport",
        "quantity": 3,
        "unit_price": 3800.00,
        "total": 11400.00
      },
      {
        "description": "Teclado Mecânico RGB",
        "quantity": 2,
        "unit_price": 8500.00,
        "total": 17000.00
      }
    ],
    "compliance": {
      "potential_fraud_flags": [],
      "recommendations": ["Verifique se subtotal + IVA = total"]
    }
  },
  "model": "gpt-4.1-mini",
  "document_type": "invoice",
  "tokens_used": {
    "input": 450,
    "output": 280,
    "total": 730
  }
}
```

**Campos importantes:**

| Campo | Descrição |
|-------|-----------|
| `analysis.supplier.name` | Nome do fornecedor extraído |
| `analysis.financial_summary.total` | Valor total da fatura |
| `analysis.items[]` | Lista detalhada de itens |
| `analysis.compliance.potential_fraud_flags` | Sinais de possível fraude |
| `tokens_used.total` | Total de tokens consumidos (para controle de custos) |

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

### Análise com OpenAI GPT-4.1-mini

- ✅ Verifique `compliance.potential_fraud_flags` antes de criar fatura automaticamente
- ✅ Se houver flags de fraude, marque a fatura para revisão manual
- ✅ Monitorize `tokens_used.total` para controlar custos da API
- ✅ Para imagens, use resolução mínima de 800px para melhor extração
- ✅ Prefira enviar imagens em PNG para melhor qualidade de OCR

### Tratamento de Erros

| Status | Significado | Ação |
|--------|-------------|------|
| `200` | Sucesso | Processar `data` |
| `400` | Formato inválido | Verificar body/ficheiro |
| `401` | Token inválido | Re-autenticar |
| `403` | Sem permissão (tenancy) | Verificar empresa/role |
| `422` | IA retornou dados inválidos | Tentar novamente |
| `429` | Quota da API excedida | Verificar billing OpenAI |
| `500` | Erro interno | Retry com backoff |
| `503` | API key não configurada | Verificar `.env` |

---

## 📞 Suporte

**Status da API:** `GET http://localhost:8000/`  
**Documentação Interativa:** `http://localhost:8000/docs` (Swagger UI)  
**Health Check IA:** `GET http://localhost:8000/api/v1/analysis/health`

**Versão:** 2.0.0 ✨ (Respostas Padronizadas)