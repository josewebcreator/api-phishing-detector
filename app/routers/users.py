from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.db import get_session
from app.controllers import users_controller
from app.views.users import UserCreate, UserRead
from fastapi.security import HTTPBearer

auth_scheme = HTTPBearer()



router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserRead, dependencies=[Depends(auth_scheme)])
async def create_user(data: UserCreate, session: AsyncSession = Depends(get_session)):
    return await users_controller.create_user(data, session)

@router.get("/", response_model=list[UserRead], dependencies=[Depends(auth_scheme)])
async def list_users(session: AsyncSession = Depends(get_session)):
    return await users_controller.list_users(session)