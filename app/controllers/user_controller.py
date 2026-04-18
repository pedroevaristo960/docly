# controllers/user_controller.py
from sqlalchemy.orm import Session

from app.services.user_service import UserService
from app.schemas.user_schema import UserCreate, UserUpdate


class UserController:

  def __init__(self):
      self.service = UserService()

  def create(self, db: Session, data: UserCreate):
      return self.service.create_user(db, data)

  def get_by_id(self, db: Session, user_id: int):
      return self.service.get_user(db, user_id)

  def get_all(self, db: Session):
      return self.service.get_all_users(db)

  def delete_by_id(self, db: Session, user_id: int):
      return self.service.delete_user(db, user_id)

  def delete_all(self, db: Session):
      return self.service.delete_all_users(db)

  def update_by_id(self, db: Session, user_id: int, data: UserUpdate):
      return self.service.update_user(db, user_id, data)

  def assign_company(self, db: Session, user_id: int, company_id: int):
      return self.service.assign_company(db, user_id, company_id)