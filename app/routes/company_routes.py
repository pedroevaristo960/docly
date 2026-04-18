# routes/company_routes.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.company_service import CompanyService
from app.schemas.company_schema import CompanyCreate, CompanyUpdate

router = APIRouter()
service = CompanyService()


@router.post("/companies")
def create_company(data: CompanyCreate, db: Session = Depends(get_db)):
    return service.create_company(db, data)


@router.get("/companies/{company_id}")
def get_company(company_id: int, db: Session = Depends(get_db)):
    return service.get_company(db, company_id)


@router.get("/companies")
def get_companies(db: Session = Depends(get_db)):
    return service.get_all_companies(db)


@router.put("/companies/{company_id}")
def update_company(company_id: int, data: CompanyUpdate, db: Session = Depends(get_db)):
    return service.update_company(db, company_id, data)


@router.delete("/companies/{company_id}")
def delete_company(company_id: int, db: Session = Depends(get_db)):
    return service.delete_company(db, company_id)