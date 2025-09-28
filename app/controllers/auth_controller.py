from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException
from app.models.users import User
from app.core.security import create_access_token, verify_password
from app.core.config import settings
from datetime import timedelta

async def authenticate_user(email: str, password: str, session: AsyncSession) -> str:
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalars().first()

    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    token = create_access_token({"sub": str(user.user_id)}, expires_delta=token_expires)
    return token