from app.models.ocr_job import OCRJob
from app.repositories.ocr_job_repository import OCRJobRepository
from app.services.document_child_service import DocumentChildService


class OCRJobService(DocumentChildService[OCRJob]):
    not_found_message = "Tarefa de OCR não encontrada"

    def __init__(self):
        self.repo = OCRJobRepository()
