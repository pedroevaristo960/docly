app/
│
├── main.py
│
├── core/
│   ├── config.py
│   ├── database.py
│   ├── security.py
│   ├── exceptions.py
│   └── middleware.py
│
├── api/
│   └── v1/
│       ├── api.py
│       └── routers/
│           ├── auth.py
│           ├── users.py
│           ├── companies.py
│           ├── documents.py
│           ├── ocr.py
│           ├── ai.py
│           ├── invoices.py
│           └── billing.py
│
├── modules/
│   │
│   ├── auth/
│   │   ├── service.py
│   │   ├── schemas.py
│   │   └── utils.py
│   │
│   ├── users/
│   │   ├── model.py
│   │   ├── repository.py
│   │   ├── service.py
│   │   └── schemas.py
│   │
│   ├── companies/
│   │   ├── model.py
│   │   ├── repository.py
│   │   ├── service.py
│   │   └── schemas.py
│   │
│   ├── documents/
│   │   ├── model.py
│   │   ├── repository.py
│   │   ├── service.py
│   │   ├── schemas.py
│   │   └── storage.py
│   │
│   ├── ocr/
│   │   ├── engine.py
│   │   ├── service.py
│   │   └── schemas.py
│   │
│   ├── ai/
│   │   ├── client.py
│   │   ├── service.py
│   │   ├── prompts.py
│   │   └── parser.py
│   │
│   ├── invoices/
│   │   ├── model.py
│   │   ├── repository.py
│   │   ├── service.py
│   │   └── schemas.py
│   │
│   └── billing/
│       ├── model.py
│       ├── service.py
│       ├── schemas.py
│       └── usage.py
│
├── dependencies/
│   ├── auth.py
│   ├── permissions.py
│   └── database.py
│
├── utils/
│   ├── file.py
│   ├── time.py
│   └── validators.py
│
└── tests/
    ├── unit/
    └── integration/