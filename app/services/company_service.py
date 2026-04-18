# services/company_service.py
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.company import Company
from app.repositories.company_repository import CompanyRepository


class CompanyService:

    def __init__(self):
        self.repo = CompanyRepository()

    def create_company(self, db: Session, data):
        company = Company(**data.model_dump())
        return self.repo.create(db, company)

    def get_company(self, db: Session, company_id: int):
        company = self.repo.get_by_id(db, company_id)

        if not company:
            raise HTTPException(status_code=404, detail="Company not found")

        return company

    def get_all_companies(self, db: Session):
        return self.repo.get_all(db)

    def update_company(self, db: Session, company_id: int, data):
        company = self.repo.get_by_id(db, company_id)

        if not company:
            raise HTTPException(status_code=404, detail="Company not found")

        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(company, key, value)

        return self.repo.update(db, company)

    def delete_company(self, db: Session, company_id: int):
        company = self.repo.get_by_id(db, company_id)

        if not company:
            raise HTTPException(status_code=404, detail="Company not found")

        self.repo.delete(db, company)
        return {"message": "Company deleted"}

    # 🧨 NOVO: DELETE ALL
    def delete_all_companies(self, db: Session):
        companies = self.repo.get_all(db)

        if not companies:
            return {"message": "No companies to delete"}

        for company in companies:
            self.repo.delete(db, company)

        return {"message": f"{len(companies)} companies deleted"}