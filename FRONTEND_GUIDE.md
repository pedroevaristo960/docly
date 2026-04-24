# 📚 Guia Completo - Integração Frontend com Docly API

**API Base:** `https://docly-xy7f.onrender.com`  
**Versão:** 2.0.0 ✨ **NOVO** - Respostas Padronizadas  
**Data:** 24 de Abril de 2026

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

4. **Novo endpoint: Atualizar Plano da Empresa**
   - `POST /api/companies/{company_id}/plan`
   - Permite mudar plan, subscription_status e Stripe IDs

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

## 🚨 Best Practices ✨ Atualizado

### Segurança

- ✅ Guarde o token em `httpOnly` cookie (não localStorage se possível)
- ✅ Envie o token apenas em HTTPS em produção
- ✅ Implemente refresh token para sessões longas

### Performance

- ✅ Use paginação (limit=50 é sensato)
- ✅ Cache faturas localmente após download
- ✅ Implemente lazy loading em listas longas

### Análise com Gemini

- ✅ Verifique `quality_assessment.overall_score` antes de criar fatura automaticamente
- ✅ Sempre mostre `compliance.recommendations` ao utilizador
- ✅ Se `potential_fraud_flags` não está vazio, marque fatura para revisão manual
- ✅ Use `processing_time_seconds` para informar ao utilizador tempo estimado

### Tratamento de Erros ✨ Atualizado

- ✅ Sempre verificar `response.ok`
- ✅ Implementar retry com backoff exponencial
- ✅ Mostrar mensagens de erro amigáveis ao utilizador
- ✅ Lembrar que DELETE agora retorna 200 OK (não 204)
- ✅ Dados de sucesso estão em `response.data` (POST/PUT/DELETE)

---

## 📞 Suporte

**Status da API:** `GET http://localhost:8000/`  
**Documentação Interativa:** `http://localhost:8000/docs` (Swagger UI)  
**Versão:** 2.0.0 ✨ (Respostas Padronizadas)
