app/
│
├── main.py
│
├── core/
│   ├── config.py           # Configurações de ambiente (Pydantic Settings)
│   ├── database.py         # Configuração do SQLAlchemy Async (SessionLocal, engine)
│   ├── security.py         # JWT, Bcrypt, Autenticação
│   ├── base_repository.py  # Abstração genérica para CRUD
│   └── errors.py           # Exceções customizadas
│
├── models/
│   ├── base.py             # DeclarativeBase do SQLAlchemy
│   ├── user.py             # Entidade User
│   ├── company.py          # Entidade Company
│   ├── document.py         # Entidade Document
│   ├── ocr_job.py          # Entidade OCRJob
│   ├── ai_extraction.py    # Entidade AIExtraction
│   ├── invoice.py          # Entidade Invoice
│   └── invoice_item.py     # Entidade InvoiceItem
│
├── repositories/           # Camada de acesso a dados (SQLAlchemy)
│   ├── user_repository.py
│   ├── company_repository.py
│   ├── document_repository.py
│   ├── ocr_job_repository.py
│   ├── ai_extraction_repository.py
│   ├── invoice_repository.py
│   └── invoice_item_repository.py
│
├── services/               # Lógica de negócio e orquestração
│   ├── user_service.py
│   ├── company_service.py
│   ├── document_service.py
│   ├── ocr_job_service.py
│   ├── ai_extraction_service.py
│   ├── invoice_service.py
│   ├── invoice_item_service.py
│   └── ai/                 # Módulo especializado em IA (Qwen, Vision)
│       ├── ai_extraction_service.py  # Pipeline de IA
│       ├── ai_integration_service.py # Orquestrador IA -> Business Logic
│       ├── model_router.py           # Roteamento de modelos
│       └── prompt_builder.py         # Engenharia de prompts
│
├── schemas/                # Validação de dados (Pydantic)
│   ├── user_schema.py
│   ├── company_schema.py
│   ├── document_schema.py
│   ├── ocr_job_schema.py
│   ├── ai_extraction_schema.py
│   ├── invoice_schema.py
│   └── invoice_item_schema.py
│
└── routes/                 # Endpoints da API (FastAPI)
    ├── auth_routes.py
    ├── user_routes.py
    ├── company_routes.py
    ├── document_routes.py
    ├── ocr_job_routes.py
    ├── ai_extraction_routes.py
    ├── invoice_routes.py
    └── invoice_item_routes.py