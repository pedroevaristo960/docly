# controllers/ocr_job_controller.py
from sqlalchemy.orm import Session

from app.services.ocr_job_service import OCRJobService
from app.schemas.ocr_job_schema import OCRJobCreate, OCRJobUpdate


class OCRJobController:

    def __init__(self):
        self.service = OCRJobService()

    def create(self, db: Session, data: OCRJobCreate):
        return self.service.create_job(db, data)

    def get_by_id(self, db: Session, job_id: int):
        return self.service.get_job(db, job_id)

    def get_all(self, db: Session):
        return self.service.get_all_jobs(db)

    def get_by_document(self, db: Session, document_id: int):
        return self.service.get_by_document(db, document_id)

    def update_by_id(self, db: Session, job_id: int, data: OCRJobUpdate):
        return self.service.update_job(db, job_id, data)

    def delete_by_id(self, db: Session, job_id: int):
        return self.service.delete_job(db, job_id)

    def delete_all(self, db: Session):
        return self.service.delete_all_jobs(db)