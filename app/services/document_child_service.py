from typing import TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.services.crud_service import CRUDService

ModelType = TypeVar("ModelType")


class DocumentChildService(CRUDService[ModelType]):
    """Recursos que pertencem a um documento (tarefas de OCR, extrações de IA)."""

    async def company_id_of(self, db: AsyncSession, obj: ModelType) -> int | None:
        return await db.scalar(select(Document.company_id).where(Document.id == obj.document_id))

    def build_filters(self, *, company_id: int | None = None, document_id: int | None = None) -> list:
        model = self.repo.model
        conditions = []
        if company_id is not None:
            conditions.append(model.document_id.in_(select(Document.id).where(Document.company_id == company_id)))
        if document_id is not None:
            conditions.append(model.document_id == document_id)
        return conditions
