# 📖 Guia de Integração Frontend - Docly API

Este documento descreve como o frontend deve interagir com a API do Docly, detalhando as rotas, payloads, respostas e a lógica por trás de cada operação.

---

## 🔐 Autenticação

A API utiliza **JWT (JSON Web Tokens)** para segurança. Quase todas as rotas exigem o header `Authorization`.

### 1. Login
- **Rota**: `POST /api/auth/login`
- **Porquê**: Obter o token de acesso para realizar operações protegidas.
- **Payload (Form Data)**:
  - `username`: Email do utilizador.
  - `password`: Senha do utilizador.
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

### Criar Empresa
- **Rota**: `POST /api/companies`
- **Payload**: `{ "name": "Nome da Empresa", "tax_id": "123456789" }`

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
    "filename": "fatura_abril.pdf",
    "file_type": "application/pdf",
    "storage_path": "/uploads/fatura_abril.pdf",
    "status": "pending"
  }
  ```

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
    "id": 1,
    "document_id": 123,
    "structured_json": {
      "supplier_name": "Google Ireland",
      "total": 120.50,
      "items": [...]
    },
    "model_used": "qwen2.5-vl-7b-instruct",
    "confidence": 0.98
  }
  ```

---

## 💰 Faturas (Invoices)

Após a extração, os dados são persistidos como uma Fatura.

### Criar/Salvar Fatura
- **Rota**: `POST /api/invoices`
- **Payload**:
  ```json
  {
    "company_id": 1,
    "document_id": 123,
    "supplier_name": "...",
    "total": 120.50,
    "currency": "EUR",
    "status": "extracted"
  }
  ```

### Listar Faturas da Empresa
- **Rota**: `GET /api/invoices`
- **Response**: Retorna todas as faturas acessíveis ao utilizador atual.

---

## 🛠 Erros Comuns

A API utiliza códigos de status HTTP padrão:
- `401 Unauthorized`: Token ausente ou inválido.
- `403 Forbidden`: Utilizador 'member' a tentar aceder a rota de 'admin'.
- `404 Not Found`: Recurso (ID) não existe.
- `422 Unprocessable Entity`: Dados de entrada inválidos ou falha de validação no Pydantic.

---

## 💡 Dicas para o Frontend

1. **Tokens**: Renove o token se receber um 401.
2. **Async**: O processamento de IA pode demorar alguns segundos. Mostre um loader no frontend ao chamar `/ai-extractions/process`.
3. **Validação**: A API valida se o email é real e se as senhas têm 8+ caracteres. Mostre essas mensagens de erro vindas da API no seu formulário.
