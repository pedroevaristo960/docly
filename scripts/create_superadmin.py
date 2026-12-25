"""
Cria o primeiro superadmin (ou promove uma conta existente).

    python -m scripts.create_superadmin --name "Ana" --email ana@empresa.com

A password é pedida no terminal, ou lida de SUPERADMIN_PASSWORD.
"""
import argparse
import asyncio
import getpass
import os

import app.main  # noqa: F401  (regista todos os modelos)
from app.core.database import SessionLocal, engine
from app.core.security import get_password_hash
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate


async def run(name: str, email: str) -> None:
    async with SessionLocal() as db:
        user = await UserRepository().get_by_email(db, email)
        if user:
            user.role = "superadmin"
            await db.commit()
            print(f"Conta existente promovida a superadmin: {email} (password inalterada)")
        else:
            password = os.getenv("SUPERADMIN_PASSWORD") or getpass.getpass("Password: ")
            data = UserCreate(name=name, email=email, password=password, role="superadmin")
            db.add(User(**{**data.model_dump(), "password": get_password_hash(password)}))
            await db.commit()
            print(f"Superadmin criado: {email}")
    await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cria ou promove um superadmin")
    parser.add_argument("--name", required=True)
    parser.add_argument("--email", required=True)
    args = parser.parse_args()
    asyncio.run(run(args.name, args.email))
