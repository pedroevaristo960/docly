from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import storage
from app.core.errors import ConflictError
from app.models.document import Document
from app.models.invoice import Invoice
from app.repositories.document_repository import DocumentRepository
from app.services.crud_service import CRUDService


class DocumentService(CRUDService[Document]):
    not_found_message = "Documento não encontrado"

    def __init__(self):
        self.repo = DocumentRepository()

    async def upload(
        self, db: AsyncSession, *, company_id: int, user_id: int, filename: str, content: bytes, mime_type: str
    ) -> Document:
        path = await storage.save(company_id, content, mime_type)
        try:
            return await self.repo.create(
                db,
                Document(
                    company_id=company_id,
                    uploaded_by_user_id=user_id,
                    filename=filename,
                    file_type=mime_type,
                    storage_path=path,
                ),
            )
        except Exception:
            await storage.delete(path, company_id)
            raise

    async def has_invoice(self, db: AsyncSession, document_id: int) -> bool:
        return await db.scalar(select(Invoice.id).where(Invoice.document_id == document_id).limit(1)) is not None

    async def delete(self, db: AsyncSession, obj: Document) -> None:
        if await self.has_invoice(db, obj.id):
            raise ConflictError("O documento tem uma fatura associada. Apaga primeiro a fatura")
        path, company_id = obj.storage_path, obj.company_id
        await self.repo.delete(db, obj)
        await storage.delete(path, company_id)
