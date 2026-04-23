# 📖 Guia de Integração Frontend - Docly API

Este documento descreve como o frontend deve interagir com a API do Docly, detalhando as rotas, payloads, respostas e a lógica por trás de cada operação.

**Versão:** 2.0.0  
**Data de Atualização:** 24 de Abril de 2026  
**Alterações Principais:** Respostas Padronizadas, Novo Endpoint de Plano, Campo text_id

---

## 📋 Estrutura de Respostas Padronizadas

A API agora retorna respostas estruturadas e consistentes em todas as operações CRUD:

### ✅ Sucesso - Criação (201 Created)

```json
{
  "success": true,
  "message": "Empresa criada com sucesso",
  "data": {
    "id": 3,
    "name": "BFA",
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

### ✅ Sucesso - Atualização (200 OK)

```json
{
  "success": true,
  "message": "Empresa atualizada com sucesso",
  "data": {
    "id": 3,
    "name": "BFA Atualizada",
    "plan": "pro",
    ...
  },
  "timestamp": "2026-04-24T10:35:00Z"
}
```

### ✅ Sucesso - Deleção (200 OK) ⚠️ Novo Formato

Anteriormente retornava `204 No Content`. Agora retorna `200 OK` com confirmação:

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

## 🔐 Autenticação

A API utiliza **JWT (JSON Web Tokens)** para segurança. Quase todas as rotas exigem o header `Authorization`.

### 1. Login

- **Rota**: `POST /api/auth/login`
- **Porquê**: Obter o token de acesso para realizar operações protegidas.
- **Payload (JSON)**:
  ```json
  {
    "email": "user@example.com",
    "password": "senha123"
  }
  ```
- **Response (200 OK)**:
  ```json
  {
    "access_token": "eyJhbG...",
    "token_type": "bearer"
  }
  ```
- **Como usar**: Guarde o `access_token` no LocalStorage ou num estado global. Em todas as requisições seguintes, envie o header:
  `Authorization: Bearer <seu_token>`

---

## 👥 Gestão de Utilizadores

### Listar Utilizadores

- **Rota**: `GET /api/users`
- **Requisito**: Apenas Admin.
- **Response**: Lista de objetos `UserResponse`.

### Criar Utilizador

- **Rota**: `POST /api/users`
- **Payload**:
  ```json
  {
    "name": "João Silva",
    "email": "joao@exemplo.com",
    "password": "senha_segura_8_char",
    "role": "member", // ou "admin"
    "company_id": 1 // opcional
  }
  ```

---

## 🏢 Empresas (Companies)

### Listar Empresas

- **Rota**: `GET /api/companies`
- **Requisito**: Admin.
- **Response**: Lista de objetos `CompanyResponse`.

### Criar Empresa

- **Rota**: `POST /api/companies`
- **Payload**:
  ```json
  {
    "name": "Nome da Empresa",
    "plan": "free",
    "subscription_status": "incomplete"
  }
  ```
- **Response (201 Created)**: `CreatedResponse` com dados da empresa incluindo `updated_at` ✨

### ✨ Atualizar Plano da Empresa (Novo)

- **Rota**: `POST /api/companies/{company_id}/plan`
- **Requisito**: Admin.
- **Porquê**: Permitir alterar o plano de subscrição, status e integração com Stripe.
- **Payload**:
  ```json
  {
    "plan": "pro",
    "subscription_status": "active",
    "stripe_subscription_id": "sub_1234567890"
  }
  ```
- **Response (200 OK)**: `UpdatedResponse` com dados atualizados
- **Planos Válidos**: `free`, `pro`, `business`

### Atualizar Empresa

- **Rota**: `PUT /api/companies/{company_id}`
- **Response**: `UpdatedResponse` com todos os campos

### Deletar Empresa

- **Rota**: `DELETE /api/companies/{company_id}`
- **Response (200 OK)**: `DeletedResponse` com `deleted_id` e `resource_type` ⚠️ (Antes era 204 No Content)

---

## 📄 Documentos (Fluxo de Upload)

Este é o início do processamento de uma fatura.

### 1. Criar Registo de Documento

- **Rota**: `POST /api/documents`
- **Porquê**: Registar metadados do arquivo antes/durante o upload.
- **Payload**:
  ```json
  {
    "company_id": 1,
    "uploaded_by_user_id": 2,
    "filename": "fatura_abril.pdf",
    "file_type": "application/pdf",
    "storage_path": "/uploads/fatura_abril.pdf",
    "text_id": null,
    "status": "pending"
  }
  ```
- **Response (201 Created)**: `CreatedResponse` com dados do documento incluindo `text_id` ✨
  - `text_id`: ID único para o texto extraído (OCR/AI) - será preenchido após processamento

### 2. Atualizar Documento

- **Rota**: `PUT /api/documents/{document_id}`
- **Campos Atualizáveis**: `filename`, `file_type`, `storage_path`, `text_id`, `status`
- **Response (200 OK)**: `UpdatedResponse` com dados atualizados

### 3. Deletar Documento

- **Rota**: `DELETE /api/documents/{document_id}`
- **Response (200 OK)**: `DeletedResponse` ⚠️ (Antes era 204 No Content)

---

## 🤖 Extração Inteligente (AI Service Layer)

Esta é a funcionalidade principal que usa o pipeline de IA (Qwen-VL).

### Processar Documento com IA

- **Rota**: `POST /api/ai-extractions/process`
- **Porquê**: Enviar o texto extraído (OCR) ou o link da imagem para que a IA extraia os dados estruturados da fatura de forma determinística.
- **Payload**:
  ```json
  {
    "document_id": 123,
    "ocr_text": "Texto bruto lido pelo OCR...", // Opcional se usar image_url
    "doc_type": "invoice",
    "model_type": "qwen",
    "image_url": "https://link-da-imagem.com/fatura.jpg" // Opcional
  }
  ```
- **Response (201 Created)**:
  ```json
  {
    "success": true,
    "message": "Documento processado e extração IA criada com sucesso",
    "data": {
      "id": 1,
      "document_id": 123,
      "raw_text": "Texto OCR...",
      "structured_json": {
        "supplier_name": "Google Ireland",
        "total": 120.50,
        "items": [...]
      },
      "model_used": "qwen2.5-vl-7b-instruct",
      "confidence": 0.98,
      "created_at": "2026-04-24T10:35:00Z"
    },
    "timestamp": "2026-04-24T10:35:00Z"
  }
  ```

---

## 💰 Faturas (Invoices)

Após a extração, os dados são persistidos como uma Fatura.

### Criar/Salvar Fatura

- **Rota**: `POST /api/invoices`
- **Response (201 Created)**: `CreatedResponse` com dados da fatura
- **Payload**:
  ```json
  {
    "company_id": 1,
    "document_id": 123,
    "supplier_name": "...",
    "total": 120.5,
    "currency": "EUR",
    "status": "extracted"
  }
  ```

### Listar Faturas da Empresa

- **Rota**: `GET /api/invoices?company_id=1&status=processed&page=1&limit=50`
- **Response**: Lista de objetos `InvoiceResponse`

### Atualizar Fatura

- **Rota**: `PUT /api/invoices/{invoice_id}`
- **Response (200 OK)**: `UpdatedResponse` com dados atualizados

### Deletar Fatura

- **Rota**: `DELETE /api/invoices/{invoice_id}`
- **Response (200 OK)**: `DeletedResponse` ⚠️ (Antes era 204 No Content)

---

## 🛠 Erros Comuns

A API utiliza códigos de status HTTP padrão:

- `201 Created`: Recursos criados com sucesso (POST)
- `200 OK`: Operações de leitura, atualização ou deleção bem-sucedidas
- `400 Bad Request`: Payload inválido
- `401 Unauthorized`: Token ausente ou inválido
- `403 Forbidden`: Utilizador 'member' a tentar aceder a rota de 'admin'
- `404 Not Found`: Recurso (ID) não existe
- `422 Unprocessable Entity`: Dados de entrada inválidos ou falha de validação no Pydantic
- `500 Internal Server Error`: Erro no servidor (ex: falha no processamento de IA)

**Exemplo de Erro de Validação:**

```json
{
  "success": false,
  "message": "Email já existe",
  "error_code": "VALIDATION_ERROR",
  "errors": {
    "email": "Este email já está registado"
  },
  "timestamp": "2026-04-24T10:40:00Z"
}
```

---

## 💡 Dicas para o Frontend

1. **Tokens**: Renove o token se receber um 401
2. **Async**: O processamento de IA pode demorar alguns segundos. Mostre um loader ao chamar `/api/ai-extractions/process`
3. **Validação**: A API valida dados. Sempre mostre mensagens de erro vindas da API
4. **Deleção**: Agora DELETE retorna `200 OK` com JSON (não mais 204) - ajuste handlers!
5. **Respostas**: Todas as operações incluem `timestamp` UTC para auditoria
