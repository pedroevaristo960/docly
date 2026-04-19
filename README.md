# Docly API

Documentação do backend do Docly, construído com FastAPI, SQLAlchemy assíncrono e Alembic.

Como este projeto é uma API e não uma interface visual, as “telas” abaixo representam os módulos e rotas principais do sistema.

## Visão Geral

O Docly organiza o fluxo de gestão de documentos em cinco etapas principais:

1. Autenticação segura (JWT + Bcrypt).
2. Gestão multitenant de empresas e utilizadores.
3. Upload e armazenamento de documentos.
4. Processamento visual e textual por OCR.
5. Inteligência Artificial (Qwen2.5-VL) para extração determinística de faturas.
6. Geração automática de entidades financeiras (Faturas e Itens).

## Como Executar

### Requisitos

- Python 3.12+
- Dependências instaladas no ambiente virtual
- Variáveis de ambiente configuradas em `.env`

### Variáveis Principais

- `DATABASE_URL`: URL principal do banco de dados.
- `SECRET_KEY`: chave usada para geração de token JWT.
- `ENV`: ambiente da aplicação, por exemplo `development`, `test` ou `production`.
- `ACCESS_TOKEN_EXPIRE_MINUTES`: tempo de expiração do token.

### Comandos Úteis

- Iniciar a aplicação: `uvicorn app.main:app --reload`
- Criar migração: `alembic revision --autogenerate -m "mensagem"`
- Aplicar migrações: `alembic upgrade head`

## Estrutura Funcional

### 1. Tela de Autenticação

Arquivo principal: [app/routes/auth_routes.py](app/routes/auth_routes.py)

Responsabilidade:

- Fazer login com e-mail e senha.
- Validar credenciais do utilizador.
- Gerar token JWT para acesso às rotas protegidas.

Endpoint principal:

- `POST /api/auth/login`

O que faz:

- Recebe `username` e `password` via formulário OAuth2.
- Procura o utilizador pelo e-mail.
- Confere a senha com hash.
- Retorna `access_token` e `token_type`.

## 2. Tela de Utilizadores

Arquivo principal: [app/routes/user_routes.py](app/routes/user_routes.py)

Responsabilidade:

- Criar utilizadores.
- Listar utilizadores.
- Consultar utilizador por ID.
- Atualizar dados do utilizador.
- Remover utilizadores.
- Associar utilizador a uma empresa.

Endpoints:

- `POST /api/users`
- `GET /api/users`
- `GET /api/users/{user_id}`
- `PUT /api/users/{user_id}`
- `DELETE /api/users/{user_id}`
- `PATCH /api/users/{user_id}/assign-company/{company_id}`

Regras importantes:

- A criação valida nome, e-mail e senha.
- A senha é armazenada com hash.
- A listagem e remoção de utilizadores exigem perfil de administrador.

## 3. Tela de Empresas

Arquivo principal: [app/routes/company_routes.py](app/routes/company_routes.py)

Responsabilidade:

- Criar empresas.
- Listar empresas.
- Consultar empresa por ID.
- Atualizar dados da empresa.
- Remover empresa.

Endpoints:

- `POST /api/companies`
- `GET /api/companies`
- `GET /api/companies/{company_id}`
- `PUT /api/companies/{company_id}`
- `DELETE /api/companies/{company_id}`

Regras importantes:

- Apenas administradores podem criar, listar, atualizar e remover empresas.
- Cada empresa pode ter utilizadores, documentos e faturas associados.

## 4. Tela de Documentos

Arquivo principal: [app/routes/document_routes.py](app/routes/document_routes.py)

Responsabilidade:

- Registar documentos enviados para o sistema.
- Listar documentos.
- Consultar documento por ID.
- Atualizar metadados do documento.
- Remover documento.

Endpoints:

- `POST /api/documents`
- `GET /api/documents`
- `GET /api/documents/{document_id}`
- `PUT /api/documents/{document_id}`
- `DELETE /api/documents/{document_id}`

Campos principais:

- `company_id`
- `uploaded_by_user_id`
- `filename`
- `file_type`
- `storage_path`
- `status`

Fluxo esperado:

- O documento entra como `pending`.
- Depois pode seguir para OCR e extração por IA.

## 5. Tela de OCR

Arquivo principal: [app/routes/ocr_job_routes.py](app/routes/ocr_job_routes.py)

Responsabilidade:

- Criar tarefas de OCR.
- Acompanhar status do processamento.
- Atualizar resultados e erros.
- Listar tarefas de OCR.

Endpoints:

- `POST /api/ocr-jobs`
- `GET /api/ocr-jobs`
- `GET /api/ocr-jobs/{job_id}`
- `PUT /api/ocr-jobs/{job_id}`
- `DELETE /api/ocr-jobs/{job_id}`

Campos principais:

- `document_id`
- `status`
- `error_message`
- `result_text`

Fluxo esperado:

- Cada OCRJob pertence a um documento.
- O status pode evoluir de `pending` para `processing`, `completed` ou `failed`.

## 6. Tela de Extração por IA

Arquivo principal: [app/routes/ai_extraction_routes.py](app/routes/ai_extraction_routes.py)

Responsabilidade:

- Criar extrações estruturadas a partir do texto do documento.
- Consultar extrações por ID.
- Listar todas as extrações.
- Atualizar extrações.
- Remover extrações.

Endpoints:

- `POST /api/ai-extractions`
- `GET /api/ai-extractions`
- `GET /api/ai-extractions/{extraction_id}`
- `PUT /api/ai-extractions/{extraction_id}`
- `DELETE /api/ai-extractions/{extraction_id}`

Campos principais:

- `document_id`
- `raw_text`
- `structured_json`
- `model_used`
- `tokens_used`
- `confidence`

Fluxo esperado:

- O texto bruto vem do OCR ou o processamento é feito via Vision (image URL).
- A IA (Qwen2.5-VL-7B) transforma o documento em JSON estruturado com alta precisão.
- O `AIIntegrationService` orquestra a conversão desse JSON em faturas e itens reais no banco de dados.
- Suporte a sinais de aprendizagem (self-validation) para melhoria contínua.

## 7. Tela de Faturas

Arquivo principal: [app/routes/invoice_routes.py](app/routes/invoice_routes.py)

Responsabilidade:

- Criar faturas.
- Listar faturas.
- Consultar fatura por ID.
- Atualizar fatura.
- Remover fatura.

Endpoints:

- `POST /api/invoices`
- `GET /api/invoices`
- `GET /api/invoices/{invoice_id}`
- `PUT /api/invoices/{invoice_id}`
- `DELETE /api/invoices/{invoice_id}`

Campos principais:

- `company_id`
- `document_id`
- `supplier_name`
- `invoice_number`
- `currency`
- `subtotal`
- `tax`
- `discount`
- `total`
- `status`
- `is_verified`

Observação:

- A fatura liga a empresa ao documento processado.
- O status ajuda a representar o estado do processamento.

## 8. Tela de Itens de Fatura

Arquivo principal: [app/routes/invoice_item_routes.py](app/routes/invoice_item_routes.py)

Responsabilidade:

- Criar itens de fatura.
- Listar itens.
- Consultar item por ID.
- Atualizar item.
- Remover item.

Endpoints:

- `POST /api/invoice-items`
- `GET /api/invoice-items`
- `GET /api/invoice-items/{item_id}`
- `PUT /api/invoice-items/{item_id}`
- `DELETE /api/invoice-items/{item_id}`

Campos principais:

- `invoice_id`
- `description`
- `quantity`
- `unit_price`
- `total`
- `category`

Fluxo esperado:

- Cada item pertence a uma fatura.
- O somatório dos itens ajuda a compor o valor final da fatura.

## Segurança e Acesso

- A API usa JWT para autenticação.
- As rotas protegidas exigem token Bearer no cabeçalho `Authorization`.
- Algumas operações administrativas exigem perfil `admin`.

## Modelo de Dados

Entidades principais:

- `Company`
- `User`
- `Document`
- `OCRJob`
- `AIExtraction`
- `Invoice`
- `InvoiceItem`

Relações principais:

- Uma empresa possui vários utilizadores.
- Uma empresa possui vários documentos.
- Um documento pode gerar um OCRJob.
- Um documento pode gerar uma AIExtraction.
- Um documento pode originar uma fatura.
- Uma fatura possui vários itens.

## Health Check

Endpoint:

- `GET /`

Resposta:

- `message`: confirmação de que a API está ativa.
- `status`: valor `ok`.

## Fluxo de Uso Recomendado

1. Criar um utilizador administrador.
2. Fazer login em `/api/auth/login`.
3. Criar uma empresa.
4. Cadastrar utilizadores e associá-los à empresa.
5. Enviar documentos.
6. Processar documento via OCR/IA (Invocando o `AIIntegrationService`).
7. Validar a extração estruturada gerada automaticamente.
8. Gerir faturas e itens no dashboard financeiro.

## Observação Final

Este README descreve a organização funcional do backend atual. Se quiser, o próximo passo pode ser detalhar cada endpoint com exemplos de request e response em JSON.
