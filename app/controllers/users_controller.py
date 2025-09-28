from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.users import User
from app.views.users import UserCreate, UserRead
from passlib.hash import bcrypt

async def create_user(data: UserCreate, session: AsyncSession) -> UserRead:
    hashed_pw = bcrypt.hash(data.password)
    new_user = User(email=data.email, password_hash=hashed_pw)
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return UserRead.model_validate(new_user)

async def list_users(session: AsyncSession) -> list[UserRead]:
    result = await session.execute(select(User))
    users = result.scalars().all()
    return [UserRead.model_validate(u) for u in users]