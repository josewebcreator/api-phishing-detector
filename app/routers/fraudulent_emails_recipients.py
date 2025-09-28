from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.db import get_session
from app.controllers import fraudulent_emails_recipients_controller
from app.views.fraudulent_emails_recipients import FraudulentEmailRecipientCreate, FraudulentEmailRecipientRead
from fastapi.security import HTTPBearer

auth_scheme = HTTPBearer()

router = APIRouter(prefix="/email-recipients", tags=["fraudulent_email_recipients"])

@router.post("/", response_model=FraudulentEmailRecipientRead, dependencies=[Depends(auth_scheme)])
async def link_email_recipient(data: FraudulentEmailRecipientCreate, session: AsyncSession = Depends(get_session)):
    return await fraudulent_emails_recipients_controller.link_email_recipient(data, session)

@router.get("/", response_model=list[FraudulentEmailRecipientRead], dependencies=[Depends(auth_scheme)])
async def list_links(session: AsyncSession = Depends(get_session)):
    return await fraudulent_emails_recipients_controller.list_links(session)