# 🚀 Plano de Melhorias - Docly Backend

**Data:** 23 de Abril de 2026  
**Objetivo:** Deixar a API 100% funcional com exportação, formatação, testes e documentação

---

## 📊 Status Verificado

### ✅ Já Implementado

- ✅ Autenticação JWT (FastAPI + Bcrypt)
- ✅ CRUD básico (Users, Companies, Invoices, Documents)
- ✅ Timestamps em models (created_at, updated_at)
- ✅ Enums para status
- ✅ Relacionamentos OneToMany
- ✅ ORM async com SQLAlchemy

### ❌ Faltando ou Incompleto

| Componente                         | Status | Impacto                                   |
| ---------------------------------- | ------ | ----------------------------------------- |
| Schemas com formatação consistente | ❌     | Alto - Dados inconsistentes para frontend |
| Exportação PDF/Excel               | ❌     | Crítico - Feature principal               |
| Endpoints filtro/busca             | ❌     | Alto - Usabilidade                        |
| Dashboard/Relatórios               | ❌     | Alto - Analytics                          |
| Soft Delete                        | ❌     | Médio - Auditoria                         |
| Validações de negócio              | ❌     | Médio - Integridade                       |
| Testes unitários                   | ❌     | Alto - Qualidade                          |
| Documentação Frontend              | ⚠️     | Crítico - Desatualizada                   |

---

## 🔧 Etapas de Implementação

### **ETAPA 1: Melhorias de Schemas (2h)**

**Objetivo:** Garantir formatação consistente e validações

- [ ] **1.1** Criar `FormatOverrides` para serialização de Decimal→float
  - Valores monetários sempre com 2 casas decimais
  - Datas em ISO8601
  - UUIDs/IDs sempre em string

- [ ] **1.2** Melhorar schemas de response

  ```python
  class InvoiceResponse:
      id: int
      total: str  # "1234.56" instead of 1234.56
      created_at: str  # "2026-04-23T14:30:00Z"
  ```

- [ ] **1.3** Adicionar validações Pydantic
  - Email válido
  - Dates não futuras
  - Valores > 0

**Arquivos:** `app/schemas/*.py`

---

### **ETAPA 2: Audit Trail & Soft Delete (1.5h)**

**Objetivo:** Capacidade de auditoria e recuperação de dados

- [ ] **2.1** Adicionar `deleted_at` aos models principais

  ```python
  deleted_at: Column(DateTime, nullable=True)
  ```

- [ ] **2.2** Criar `BaseRepository` com métodos audit
  - `get_all()` não retorna deletados
  - `restore(id)` reverte soft delete
  - `query_with_history()` retorna tudo

- [ ] **2.3** Adicionar middleware para `updated_by`, `deleted_by`

**Arquivos:** `app/models/base.py`, `app/core/base_repository.py`

---

### **ETAPA 3: Endpoints de Filtro & Busca (2.5h)**

**Objetivo:** Permitir queries complexas sem sobrecarga

- [ ] **3.1** Invoice - Listar com filtros avançados

  ```
  GET /api/invoices/search?
    company_id=1&
    status=processed&
    date_from=2026-01-01&
    date_to=2026-04-23&
    min_total=100&
    max_total=5000&
    page=1&limit=50
  ```

- [ ] **3.2** Document - Buscar por filename/status
- [ ] **3.3** Company - Listar com estatísticas inline

**Arquivos:** `app/routes/invoice_routes.py`, repositórios

---

### **ETAPA 4: Exportação PDF/Excel (3h)**

**Objetivo:** Feature principal - gerar relatórios

- [ ] **4.1** Instalar dependências

  ```bash
  pip install python-docx openpyxl reportlab
  ```

- [ ] **4.2** Criar `ExportService`

  ```python
  class ExportService:
      async def export_invoices_excel(invoices, format_options)
      async def export_invoices_pdf(invoices, format_options)
  ```

- [ ] **4.3** Endpoints de export

  ```
  GET /api/invoices/{id}/export/pdf
  GET /api/invoices/{id}/export/excel
  GET /api/invoices/export/bulk?ids=1,2,3&format=xlsx
  ```

- [ ] **4.4** Template formatting
  - Logo da empresa
  - Cabeçalho/rodapé profissional
  - Tabelas com alignment
  - Totais destacados

**Arquivos:** `app/services/export_service.py`, `app/routes/export_routes.py`

---

### **ETAPA 5: Dashboard & Relatórios (2h)**

**Objetivo:** Analytics para tomada de decisão

- [ ] **5.1** Endpoint `/api/dashboard/summary`

  ```json
  {
    "total_invoices": 1450,
    "total_value": "125450.00",
    "pending": 23,
    "verified": 1200,
    "failed": 12,
    "top_suppliers": [...],
    "monthly_trend": [...]
  }
  ```

- [ ] **5.2** Relatórios por período

  ```
  GET /api/reports/monthly?year=2026&month=4
  GET /api/reports/company/{id}?period=Q1
  ```

- [ ] **5.3** Gráficos data-ready
  - Invoice status distribution
  - Revenue trend
  - Top suppliers by value

**Arquivos:** `app/services/dashboard_service.py`, `app/routes/dashboard_routes.py`

---

### **ETAPA 6: Melhorias de Validação (1.5h)**

**Objetivo:** Integridade de dados

- [ ] **6.1** Invoice validation service
  - Total = subtotal - discount + tax
  - Datas lógicas (issue < due)
  - Supplier_tax_id format país

- [ ] **6.2** Cascade delete constraints
  - Documents → Invoices → Items
  - Verificar órfãos

- [ ] **6.3** Error handling consistente
  - Custom exceptions
  - HTTP codes corretos
  - Mensagens claras

**Arquivos:** `app/core/errors.py`, services

---

### **ETAPA 7: Testes (3h)**

**Objetivo:** Garantir funcionamento

- [ ] **7.1** Fixture setup (DB limpo)
  - `conftest.py` com cliente async
  - Factory para criar objetos teste

- [ ] **7.2** Testes de rotas
  - Happy path (200, 201)
  - Error paths (401, 404, 422)
  - Permissions (admin vs member)

- [ ] **7.3** Testes de integração
  - Full flow: upload → OCR → AI → Export

**Arquivos:** `tests/` (novo)

---

### **ETAPA 8: Documentação Frontend (2h)**

**Objetivo:** Guia completo com exemplos

**Novo arquivo:** `FRONTEND_GUIDE.md` com:

1. Setup (headers, auth flow)
2. Exemplos cURL/JavaScript para cada endpoint
3. Fluxo completo de caso de uso
4. Schemas com validação
5. Códigos de erro e soluções
6. Rate limits e best practices

---

## 📈 Estimativa de Esforço

| Etapa               | Horas     | Status          |
| ------------------- | --------- | --------------- |
| 1. Schemas          | 2h        | 🔴 Não iniciado |
| 2. Audit Trail      | 1.5h      | 🔴 Não iniciado |
| 3. Filtro/Busca     | 2.5h      | 🔴 Não iniciado |
| 4. Export PDF/Excel | 3h        | 🔴 Não iniciado |
| 5. Dashboard        | 2h        | 🔴 Não iniciado |
| 6. Validações       | 1.5h      | 🔴 Não iniciado |
| 7. Testes           | 3h        | 🔴 Não iniciado |
| 8. Documentação     | 2h        | 🔴 Não iniciado |
| **TOTAL**           | **17.5h** | 🔴 Não iniciado |

---

## 🎯 Sequência Recomendada

1. ✅ Corrigir auth (FEITO - JSON login)
2. → **Etapa 1** (Schemas) - Fundação
3. → **Etapa 3** (Filtro) - Usabilidade
4. → **Etapa 4** (Export) - Feature crítica
5. → **Etapa 5** (Dashboard) - Analytics
6. → **Etapa 2** (Audit) - Governança
7. → **Etapa 6** (Validações) - Integridade
8. → **Etapa 7** (Testes) - Confiança
9. → **Etapa 8** (Doc) - Frontend ready

---

## 🚀 Quick Wins (próximas 2h)

Se quer resultado rápido, comece por:

1. Melhorar schemas InvoiceResponse (formatação)
2. Adicionar endpoint `GET /api/invoices/search`
3. Criar endpoint `GET /api/invoices/{id}/export/xlsx`

Isso cobre 80% do MVP solicitado.
