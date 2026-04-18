# services/user_service.py
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.user import User
from app.repositories.user_repository import UserRepository


class UserService:

  def __init__(self):
      self.repo = UserRepository()

  def create_user(self, db: Session, data):
      user = User(**data.model_dump())
      return self.repo.create(db, user)

  def get_user(self, db: Session, user_id: int):
      user = self.repo.get_by_id(db, user_id)

      if not user:
          raise HTTPException(status_code=404, detail="User not found")

      return user

  def get_all_users(self, db: Session):
      return self.repo.get_all(db)

  def delete_user(self, db: Session, user_id: int):
      user = self.repo.get_by_id(db, user_id)

      if not user:
          raise HTTPException(status_code=404, detail="User not found")

      return self.repo.delete_by_id(db, user_id)

  def delete_all_users(self, db: Session):
      self.repo.delete_all(db)
      return {"message": "All users deleted"}

  def update_user(self, db: Session, user_id: int, data):
      user = self.repo.get_by_id(db, user_id)

      if not user:
          raise HTTPException(status_code=404, detail="User not found")

      update_data = data.model_dump(exclude_unset=True)

      for key, value in update_data.items():
          setattr(user, key, value)

      return self.repo.update(db, user)

  def assign_company(self, db: Session, user_id: int, company_id: int):
      user = self.repo.get_by_id(db, user_id)

      if not user:
          raise HTTPException(status_code=404, detail="User not found")

      user.company_id = company_id
      return self.repo.update(db, user)