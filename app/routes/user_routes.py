# routes/user_routes.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.controllers.user_controller import UserController
from app.schemas.user_schema import UserCreate, UserUpdate

router = APIRouter()
controller = UserController()


@router.post("/users")
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    return controller.create(db, data)


@router.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    return controller.get_by_id(db, user_id)


@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    return controller.get_all(db)


@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    return controller.delete_by_id(db, user_id)


@router.delete("/users")
def delete_all_users(db: Session = Depends(get_db)):
    return controller.delete_all(db)


@router.put("/users/{user_id}")
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db)):
    return controller.update_by_id(db, user_id, data)


@router.patch("/users/{user_id}/assign-company/{company_id}")
def assign_company(user_id: int, company_id: int, db: Session = Depends(get_db)):
    return controller.assign_company(db, user_id, company_id)