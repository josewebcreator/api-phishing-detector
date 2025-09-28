from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.db import get_session
from app.controllers import recipients_controller
from app.views.recipients import RecipientCreate, RecipientRead
from fastapi.security import HTTPBearer

auth_scheme = HTTPBearer()

router = APIRouter(prefix="/recipients", tags=["recipients"])

@router.post("/", response_model=RecipientRead, dependencies=[Depends(auth_scheme)])
async def create_recipient(data: RecipientCreate, session: AsyncSession = Depends(get_session)):
    return await recipients_controller.create_recipient(data, session)

@router.get("/", response_model=list[RecipientRead], dependencies=[Depends(auth_scheme)])
async def list_recipients(session: AsyncSession = Depends(get_session)):
    return await recipients_controller.list_recipients(session)