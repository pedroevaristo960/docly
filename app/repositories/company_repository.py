# repositories/company_repository.py
from sqlalchemy.orm import Session
from app.models.company import Company


class CompanyRepository:

    def create(self, db: Session, company: Company):
        db.add(company)
        db.commit()
        db.refresh(company)
        return company

    def get_by_id(self, db: Session, company_id: int):
        return db.query(Company).filter(Company.id == company_id).first()

    def get_all(self, db: Session):
        return db.query(Company).all()

    def update(self, db: Session, company: Company):
        db.commit()
        db.refresh(company)
        return company

    def delete(self, db: Session, company: Company):
        db.delete(company)
        db.commit()