from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.db import get_session
from app.controllers.fraudulent_emails_controller import get_email_with_recipients
from app.views.fraudulent_emails import FraudulentEmailWithRecipients
from fastapi.security import OAuth2PasswordBearer
import uuid
from fastapi.security import HTTPBearer

auth_scheme = HTTPBearer()

router = APIRouter(prefix="/emails", tags=["fraudulent_emails"])

@router.get(
    "/{email_id}/recipients",
    response_model=FraudulentEmailWithRecipients,
    dependencies=[Depends(auth_scheme)]  # 👈 protección con JWT
)
async def get_email_recipients(
    email_id: uuid.UUID,
    session: AsyncSession = Depends(get_session)
):
    email = await get_email_with_recipients(email_id, session)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    return email