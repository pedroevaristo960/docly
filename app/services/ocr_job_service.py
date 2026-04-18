# services/ocr_job_service.py
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.ocr_job import OCRJob
from app.repositories.ocr_job_repository import OCRJobRepository


class OCRJobService:

    def __init__(self):
        self.repo = OCRJobRepository()

    def create_job(self, db: Session, data):
        job = OCRJob(**data.model_dump())
        return self.repo.create(db, job)

    def get_job(self, db: Session, job_id: int):
        job = self.repo.get_by_id(db, job_id)

        if not job:
            raise HTTPException(status_code=404, detail="OCR Job not found")

        return job

    def get_all_jobs(self, db: Session):
        return self.repo.get_all(db)

    def get_by_document(self, db: Session, document_id: int):
        return self.repo.get_by_document(db, document_id)

    def update_job(self, db: Session, job_id: int, data):
        job = self.repo.get_by_id(db, job_id)

        if not job:
            raise HTTPException(status_code=404, detail="OCR Job not found")

        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(job, k, v)

        return self.repo.update(db, job)

    def delete_job(self, db: Session, job_id: int):
        job = self.repo.get_by_id(db, job_id)

        if not job:
            raise HTTPException(status_code=404, detail="OCR Job not found")

        self.repo.delete(db, job)
        return {"message": "OCR Job deleted"}

    def delete_all_jobs(self, db: Session):
        self.repo.delete_all(db)
        return {"message": "All OCR jobs deleted"}