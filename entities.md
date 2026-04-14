# 🚀 ENTIDADES ESSENCIAIS (VERSÃO ENXUTA E CORRETA)

---

## 🧱 🏢 1) Company

👉 dono do sistema (B2B SaaS)

### Campos:
- id
- name
- plan
- subscription_status
- stripe_customer_id
- created_at

---

## 👤 2) User

👉 pessoas da empresa

### Campos:
- id
- company_id
- name
- email
- password_hash
- role
- created_at

---

## 📄 3) Document

👉 entrada do sistema (arquivo enviado)

### Campos:
- id
- company_id
- uploaded_by_user_id
- filename
- file_type
- storage_path
- status
- created_at

---

## 🔍 4) OCRJob

👉 imagem/pdf → texto

### Campos:
- id
- document_id
- engine
- extracted_text
- confidence_score
- status
- created_at

---

## 🤖 5) AIExtraction

👉 texto → JSON estruturado

### Campos:
- id
- document_id
- raw_text
- structured_json
- model_used
- confidence
- created_at

---

# 🧠 RESUMO FINAL (MÍNIMO REAL DO SISTEMA)

```
Company
 ├── Users
 ├── Documents
 │     ├── OCRJob
 │     └── AIExtraction
```