import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.db.models import User


class UserService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def create(self, email: str, plain_password: str) -> User:
        existing = await self.get_by_email(email)
        if existing:
            raise ValueError("email already registered")
        user = User(email=email, hashed_password=hash_password(plain_password))
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user
