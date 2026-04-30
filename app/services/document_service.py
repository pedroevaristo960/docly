from sqlalchemy.ext.asyncio import AsyncSession
from app.models.document import Document
from app.repositories.document_repository import DocumentRepository
from app.core.errors import NotFoundError

class DocumentService:
    def __init__(self):
        self.repo = DocumentRepository()

    async def create(self, db: AsyncSession, data) -> Document:
        document = Document(**data.model_dump())
        return await self.repo.create(db, document)

    async def get_by_id(self, db: AsyncSession, document_id: int) -> Document:
        document = await self.repo.get_by_id(db, document_id)
        if not document:
            raise NotFoundError("Documento não encontrado")
        return document

    async def get_all(self, db: AsyncSession) -> list[Document]:
        return await self.repo.get_all(db)

    async def get_all_by_company(self, db: AsyncSession, company_id: int) -> list[Document]:
        return await self.repo.get_by_company(db, company_id)

    async def update_by_id(self, db: AsyncSession, document_id: int, data) -> Document:
        document = await self.get_by_id(db, document_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(document, key, value)
        return await self.repo.update(db, document)

    async def delete_by_id(self, db: AsyncSession, document_id: int):
        document = await self.get_by_id(db, document_id)
        await self.repo.delete(db, document)
        return {"message": "Documento apagado"}
