from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy import text

from app.core.config import get_settings
from app.core.error_handlers import register_error_handlers
from app.routes.common import DB
from app.routes.ai_extraction_routes import router as ai_extraction_router
from app.routes.company_routes import router as company_router
from app.routes.document_routes import router as document_router
from app.routes.invoice_item_routes import router as invoice_item_router
from app.routes.invoice_routes import router as invoice_router
from app.routes.ocr_job_routes import router as ocr_job_router
from app.routes.user_routes import router as user_router
from app.routes.auth_routes import router as auth_router
from app.routes.export_routes import router as export_router
from app.routes.dashboard_routes import router as dashboard_router
from app.routes.document_analysis_routes import router as document_analysis_router
from app.routes.model_selection_routes import router as model_selection_router

app = FastAPI(
    title="Docly API",
    version="2.2.0",
    description="Gestão de documentos e extração de faturas com IA. "
    "Carrega em **Authorize** e entra com o teu email e password.",
)

# A autenticação é por header (Bearer), não por cookies: não precisa de credentials.
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)
register_error_handlers(app)

# 🔗 Rotas
app.include_router(ai_extraction_router, prefix="/api")
app.include_router(company_router, prefix="/api")
app.include_router(document_router, prefix="/api")
app.include_router(invoice_item_router, prefix="/api")
app.include_router(invoice_router, prefix="/api")
app.include_router(ocr_job_router, prefix="/api")
app.include_router(user_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(export_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
app.include_router(document_analysis_router)
app.include_router(model_selection_router)


# 🧪 Health check
@app.get("/")
def root():
    return {
        "message": "API is running 🚀",
        "status": "ok"
    }


@app.head("/")
def root_head():
    return Response(status_code=200)


@app.get("/health", tags=["Health"])
async def health(db: DB):
    """Confirma que a API responde e que a base de dados está acessível."""
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}
