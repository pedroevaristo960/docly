# repositories/ocr_job_repository.py
from sqlalchemy.orm import Session
from app.models.ocr_job import OCRJob


class OCRJobRepository:

    def create(self, db: Session, job: OCRJob):
        db.add(job)
        db.commit()
        db.refresh(job)
        return job

    def get_by_id(self, db: Session, job_id: int):
        return db.query(OCRJob).filter(OCRJob.id == job_id).first()

    def get_all(self, db: Session):
        return db.query(OCRJob).all()

    def get_by_document(self, db: Session, document_id: int):
        return db.query(OCRJob).filter(OCRJob.document_id == document_id).all()

    def update(self, db: Session, job: OCRJob):
        db.commit()
        db.refresh(job)
        return job

    def delete(self, db: Session, job: OCRJob):
        db.delete(job)
        db.commit()

    def delete_all(self, db: Session):
        db.query(OCRJob).delete()
        db.commit()