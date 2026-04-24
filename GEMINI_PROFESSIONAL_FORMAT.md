# 🏢 Análise Profissional de Faturas - Formato Estruturado

**Data**: 24 de Abril de 2026  
**Status**: ✅ Novo Formato Profissional Implementado  
**Compatibilidade**: Com modelos de banco de dados existentes

---

## 📋 Visão Geral

O novo formato de análise é **profissional, estruturado e otimizado para faturas** e documentos financeiros sérios. Diferente do formato genérico anterior, este formato:

✅ **Extrai dados reais de faturas** (não "insights genéricos")  
✅ **Segue o modelo Invoice do banco de dados**  
✅ **Estrutura itens com detalhes completos**  
✅ **Identifica problemas reais** (fraude, inconsistências)  
✅ **Fornece recomendações acionáveis**  
✅ **Avalia qualidade de dados**  
✅ **Verifica conformidade**

---

## 📊 Estrutura JSON Profissional

```json
{
  "document_type": "invoice",
  "extracted_invoice_number": "INV-2024-001234",
  "confidence_overall": 0.95,

  "supplier": {
    "name": "Nome da Empresa Fornecedora",
    "tax_id": "CNPJ: 12.345.678/0001-99",
    "email": "contato@empresa.com",
    "phone": "+55 11 98765-4321",
    "address": "Rua Exemplo, 123, São Paulo, SP",
    "confidence": 0.95
  },

  "dates": {
    "issue_date": "2024-04-20",
    "due_date": "2024-05-20",
    "payment_terms": "30 dias",
    "confidence": 0.95
  },

  "financial_summary": {
    "currency": "BRL",
    "subtotal": 1000.0,
    "tax_amount": 150.0,
    "discount_amount": 0.0,
    "total": 1150.0,
    "tax_rate": 0.15,
    "confidence": 0.98
  },

  "items": [
    {
      "description": "Serviço de Consultoria - Horas: 40",
      "quantity": 40,
      "unit_price": 25.0,
      "total": 1000.0,
      "category": "Serviços Profissionais",
      "tax_rate": 0.15,
      "confidence": 0.95
    },
    {
      "description": "Passagens Aéreas - Ida e Volta",
      "quantity": 2,
      "unit_price": 500.0,
      "total": 1000.0,
      "category": "Deslocamento",
      "tax_rate": 0.05,
      "confidence": 0.9
    }
  ],

  "quality_assessment": {
    "overall_score": 92,
    "completeness": 95,
    "consistency": 90,
    "format_compliance": 90,
    "issues": ["Campo endereço do cliente ausente", "Banco não especificado para transferência"]
  },

  "compliance": {
    "has_required_fields": true,
    "potential_fraud_flags": [],
    "missing_information": ["endereco_cliente", "dados_bancarios"],
    "suspicious_patterns": [],
    "recommendations": [
      "Verificar se imposto foi calculado corretamente (15% sobre subtotal)",
      "Solicitar referência bancária do fornecedor",
      "Validar que o total está correto: 1000 + 150 - 0 = 1150"
    ]
  },

  "raw_text": "FATURA Nº INV-2024-001234\n\nEMITENTE: Nome da Empresa...",
  "document_summary": "Fatura emitida pela [Empresa] em 20/04/2024 referente a serviços de consultoria no valor total de R$ 1.150,00.",
  "processing_notes": "Fatura em ótimo estado, OCR perfeito, todos os dados extraídos com sucesso.",
  "ocr_quality": 0.98
}
```

---

## 📐 Estrutura Detalhada

### 🔹 Informações Básicas

| Campo                      | Tipo        | Descrição                                       |
| -------------------------- | ----------- | ----------------------------------------------- |
| `document_type`            | string      | Tipo identificado (invoice, bill, receipt, etc) |
| `extracted_invoice_number` | string      | Número da fatura extraído                       |
| `confidence_overall`       | float (0-1) | Confiança geral da análise                      |

---

### 🔹 Dados do Fornecedor (`supplier`)

| Campo        | Tipo        | Descrição                   |
| ------------ | ----------- | --------------------------- |
| `name`       | string      | Nome da empresa fornecedora |
| `tax_id`     | string      | CNPJ, CPF, ou Tax ID        |
| `email`      | string      | Email de contato            |
| `phone`      | string      | Telefone                    |
| `address`    | string      | Endereço completo           |
| `confidence` | float (0-1) | Confiança na extração       |

---

### 🔹 Datas (`dates`)

| Campo           | Tipo         | Descrição                         |
| --------------- | ------------ | --------------------------------- |
| `issue_date`    | string (ISO) | Data de emissão (YYYY-MM-DD)      |
| `due_date`      | string (ISO) | Data de vencimento (YYYY-MM-DD)   |
| `payment_terms` | string       | Termos (ex: "30 dias", "à vista") |
| `confidence`    | float (0-1)  | Confiança na extração             |

---

### 🔹 Resumo Financeiro (`financial_summary`)

| Campo             | Tipo        | Descrição                                 |
| ----------------- | ----------- | ----------------------------------------- |
| `currency`        | string      | Moeda (BRL, USD, EUR, etc)                |
| `subtotal`        | float       | Subtotal antes de impostos                |
| `tax_amount`      | float       | Total de impostos (valor absoluto)        |
| `discount_amount` | float       | Desconto aplicado                         |
| `total`           | float       | Total final                               |
| `tax_rate`        | float       | Taxa de imposto (percentual: 0.15 = 15%)  |
| `confidence`      | float (0-1) | Confiança (especialmente importante aqui) |

**Validação**: `subtotal + tax_amount - discount_amount = total`

---

### 🔹 Itens (`items`)

Array de itens, cada um com:

| Campo         | Tipo        | Descrição                           |
| ------------- | ----------- | ----------------------------------- |
| `description` | string      | Descrição do item/serviço           |
| `quantity`    | float       | Quantidade                          |
| `unit_price`  | float       | Preço unitário                      |
| `total`       | float       | Subtotal (quantity × unit_price)    |
| `category`    | string      | Categoria (Serviços, Produtos, etc) |
| `tax_rate`    | float       | Taxa de imposto do item (opcional)  |
| `confidence`  | float (0-1) | Confiança na extração               |

---

### 🔹 Avaliação de Qualidade (`quality_assessment`)

| Campo               | Tipo        | Descrição                      |
| ------------------- | ----------- | ------------------------------ |
| `overall_score`     | int (0-100) | Score geral de qualidade       |
| `completeness`      | int (0-100) | Percentual de preenchimento    |
| `consistency`       | int (0-100) | Consistência dos dados         |
| `format_compliance` | int (0-100) | Conformidade com padrão        |
| `issues`            | array       | Lista de problemas encontrados |

**Score Overall** = Mediana dos demais scores

---

### 🔹 Conformidade (`compliance`)

| Campo                   | Tipo  | Descrição                       |
| ----------------------- | ----- | ------------------------------- |
| `has_required_fields`   | bool  | Tem todos campos obrigatórios?  |
| `potential_fraud_flags` | array | Possíveis sinais de fraude      |
| `missing_information`   | array | Campos faltando                 |
| `suspicious_patterns`   | array | Padrões suspeitos identificados |
| `recommendations`       | array | Recomendações de ação           |

---

### 🔹 Análise e Metadados

| Campo              | Tipo        | Descrição                     |
| ------------------ | ----------- | ----------------------------- |
| `raw_text`         | string      | Texto completo extraído       |
| `document_summary` | string      | Resumo executivo (1-2 frases) |
| `processing_notes` | string      | Notas adicionais              |
| `ocr_quality`      | float (0-1) | Qualidade do OCR (opcional)   |

---

## 🚀 Como Usar

### 1. Análise de Texto

```bash
curl -X POST http://localhost:8000/api/v1/analysis/analyze/text \
  -H "Content-Type: application/json" \
  -d '{
    "texto": "FATURA Nº INV-2024-001234...",
    "document_type": "invoice"
  }'
```

### 2. Análise de Arquivo

```bash
curl -X POST http://localhost:8000/api/v1/analysis/analyze/file \
  -F "file=@fatura.pdf" \
  -F "document_type=invoice"
```

### 3. Análise Base64

```bash
curl -X POST http://localhost:8000/api/v1/analysis/analyze/base64 \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d 'file_data=JVBERi0x...&mime_type=application/pdf&document_type=invoice'
```

---

## 🔧 Python - Integração Direta

```python
from app.services.ai.gemini_document_analyzer import GeminiDocumentAnalyzer
import asyncio

async def analisar_fatura():
    analyzer = GeminiDocumentAnalyzer()

    # Análise de texto
    resultado = await analyzer.analyze_text(
        "Texto da fatura aqui...",
        document_type="invoice"
    )

    # Acessar dados estruturados
    supplier = resultado["analysis"]["supplier"]
    financial = resultado["analysis"]["financial_summary"]
    items = resultado["analysis"]["items"]
    compliance = resultado["analysis"]["compliance"]

    print(f"Fornecedor: {supplier['name']}")
    print(f"Total: {financial['total']} {financial['currency']}")
    print(f"Itens: {len(items)}")
    print(f"Bandeiras de fraude: {compliance['potential_fraud_flags']}")

asyncio.run(analisar_fatura())
```

---

## 💾 Salvar em Banco de Dados

O resultado pode ser salvo direto no `AIExtraction`:

```python
# Dados já estruturados
extraction = AIExtraction(
    document_id=doc_id,
    raw_text=analysis["raw_text"],
    structured_json=analysis,  # Toda a análise estruturada
    model_used="gemini-1.5-pro",
    tokens_used=tokens,
    confidence=analysis["confidence_overall"]
)

db.add(extraction)
db.commit()
```

E depois criar `Invoice` com os dados:

```python
invoice = Invoice(
    company_id=company_id,
    document_id=doc_id,
    supplier_name=analysis["supplier"]["name"],
    supplier_tax_id=analysis["supplier"]["tax_id"],
    invoice_number=analysis["extracted_invoice_number"],
    currency=analysis["financial_summary"]["currency"],
    subtotal=analysis["financial_summary"]["subtotal"],
    tax=analysis["financial_summary"]["tax_amount"],
    discount=analysis["financial_summary"]["discount_amount"],
    total=analysis["financial_summary"]["total"],
    issue_date=parse_date(analysis["dates"]["issue_date"]),
    due_date=parse_date(analysis["dates"]["due_date"]),
    ai_model="gemini-1.5-pro",
    ai_confidence=analysis["confidence_overall"],
    ocr_confidence=analysis["ocr_quality"],
    status="ai_done"
)

db.add(invoice)
db.commit()

# Criar items
for item in analysis["items"]:
    invoice_item = InvoiceItem(
        invoice_id=invoice.id,
        description=item["description"],
        quantity=item["quantity"],
        unit_price=item["unit_price"],
        total=item["total"],
        category=item["category"]
    )
    db.add(invoice_item)

db.commit()
```

---

## ⚠️ Importantes

### Validações Críticas

✅ **Total**: `subtotal + tax_amount - discount_amount = total`  
✅ **Items**: `quantity × unit_price = item_total`  
✅ **Confidence**: Sempre entre 0 e 1  
✅ **Datas**: Sempre em formato ISO 8601 (YYYY-MM-DD)

### Quando Confiança é Baixa

Se `confidence_overall < 0.7`:

- 🔴 Requer revisão manual obrigatória
- 🔴 Não processar automaticamente
- 🔴 Enviar para fila de revisão

### Campos Null

Se um campo não existe no documento:

- ❌ Não deixe vazio ""
- ✅ Use `null`
- ❌ Não omita o campo

---

## 🎯 Casos de Uso

### ✅ Aceitar (Score >= 85%)

```json
{
  "quality_assessment": {
    "overall_score": 92,
    "has_required_fields": true
  },
  "compliance": {
    "potential_fraud_flags": [],
    "recommendations": ["Verificar endereço"]
  }
}
```

### ⚠️ Revisar (Score 60-84%, ou bandeiras)

```json
{
  "quality_assessment": {
    "overall_score": 72,
    "issues": ["OCR ruim", "Moeda inconsistente"]
  },
  "compliance": {
    "potential_fraud_flags": ["Valor muito alto para categoria"],
    "recommendations": ["Ligar para fornecedor"]
  }
}
```

### ❌ Rejeitar (Score < 60%, ou fraude detectada)

```json
{
  "quality_assessment": {
    "overall_score": 45,
    "issues": ["Documento ilegível", "Dados incoerentes"]
  },
  "compliance": {
    "potential_fraud_flags": ["CNPJ inválido", "Datas inconsistentes"],
    "recommendations": ["Rejeitar automaticamente"]
  }
}
```

---

## 📞 Suporte

**Documentação Completa**: `GEMINI_INTEGRATION_GUIDE.md`  
**Exemplos**: `examples/gemini_usage_examples.py`  
**Testes**: `python test_gemini_integration.py`

---

**Versão**: 2.0.0 (Profissional)  
**Data**: 24 de Abril de 2026  
**Status**: ✅ Pronto para Produção
