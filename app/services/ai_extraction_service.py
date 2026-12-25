from app.models.ai_extraction import AIExtraction
from app.repositories.ai_extraction_repository import AIExtractionRepository
from app.services.document_child_service import DocumentChildService


class AIExtractionService(DocumentChildService[AIExtraction]):
    not_found_message = "Extração não encontrada"

    def __init__(self):
        self.repo = AIExtractionRepository()
