# Arquitetura

O Docly é uma API FastAPI assíncrona com PostgreSQL. Cada empresa só acede aos seus dados; o superadmin acede a todos.

## Camadas

```
pedido HTTP → routes → services → repositories → models → PostgreSQL
                          ├→ core/storage  → disco
                          └→ services/ai   → OpenAI / Hugging Face
```

| Camada | Responsabilidade |
|---|---|
| `routes/` | HTTP, permissões por papel e formato da resposta |
| `schemas/` | Validação da entrada e forma da saída |
| `services/` | Regras de negócio; `CRUDService` traz as operações comuns |
| `repositories/` | Consultas; `BaseRepository` traz criação, leitura, paginação e remoção |
| `models/` | Tabelas SQLAlchemy |
| `core/` | Configuração, sessão, segurança, permissões, erros e ficheiros |

`routes/common.py` define as dependências `DB`, `CurrentUser`, `AdminUser`, `SuperadminUser` e `Page`.

## Dados

```
Company ─┬─ User
         ├─ Document ─┬─ OCRJob
         │            ├─ AIExtraction
         │            └─ Invoice ── InvoiceItem
         └─ Invoice
```

`Document` e `Invoice` guardam o `company_id`. `OCRJob` e `AIExtraction` herdam a empresa do documento, e `InvoiceItem` herda-a da fatura.

## Isolamento entre empresas

As regras estão em `app/core/permissions.py`:

| Função | Uso |
|---|---|
| `ensure_company_access` | Recusa com `403` um registo de outra empresa; é chamada por `get_for_user` |
| `company_scope` | Devolve a empresa pela qual filtrar uma listagem |
| `company_for_create` | Devolve a empresa a que um registo novo fica associado |

Em `company_scope`, `None` significa "todas as empresas" e só é devolvido a superadmins. Um utilizador sem empresa é recusado.

## Autenticação

O login devolve um JWT assinado com HS256. O utilizador é lido da base de dados em cada pedido, por isso uma mudança de papel ou a remoção da conta têm efeito imediato. As passwords são guardadas com bcrypt.

## Processamento de um documento

1. `POST /documents/upload` valida o tamanho e o tipo real do ficheiro, pela assinatura, e guarda-o em `STORAGE_PATH/<empresa>/`.
2. `POST /documents/{id}/process` recusa documentos que já tenham fatura e reserva o documento com uma atualização atómica para `processing`.
3. O ficheiro é enviado ao modelo de IA, que devolve a análise estruturada.
4. A extração, a fatura e os itens são gravados numa só transação e o documento fica `completed`.
5. A fatura fica `needs_review` se houver motivos de revisão (confiança, totais, moeda ou alertas); caso contrário, `processed`.

Se algo falhar, a transação é anulada e o documento fica `failed`, podendo ser processado de novo.

## Erros

`core/error_handlers.py` converte todas as exceções para o mesmo formato. Os serviços lançam as classes de `core/errors.py`. Erros inesperados ficam no log e o cliente recebe apenas uma mensagem genérica.

## Acrescentar um recurso

1. Cria o modelo e a migração: `alembic revision --autogenerate -m "descrição"`. Revê o ficheiro gerado.
2. Cria os schemas e o repositório.
3. Cria o serviço a partir de `CRUDService`. Se o modelo não tiver `company_id`, redefine `company_id_of`.
4. Cria as rotas com `get_for_user` e `company_scope`, e regista o router em `app/main.py`.
5. Testa o acesso da própria empresa, de outra empresa e de um utilizador sem empresa.
6. Documenta em `API_DOCUMENTATION.md`.

## Limitações atuais

- O processamento corre dentro do pedido HTTP, sem fila. Se o servidor parar a meio, o documento fica em `processing`.
- Os ficheiros ficam em disco local, o que impede várias instâncias sem um volume partilhado.
- A API não executa OCR; `OCRJob` só regista tarefas externas.
