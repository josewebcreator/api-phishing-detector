from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
import uuid

from app.core.db import get_session
from app.controllers.fraudulent_emails_controller import (
    create_email_with_recipients,
    create_email_from_ai,
    get_email_with_recipients,
)
from app.views.fraudulent_emails import FraudulentEmailWithRecipients
from app.services.gemini_service import classify_email_html

auth_scheme = HTTPBearer()
router = APIRouter(prefix="/emails", tags=["fraudulent_emails"])

# 👇 Definición del request
class EmailHTMLRequest(BaseModel):
    html_body: str

@router.get(
    "/{email_id}/recipients",
    response_model=FraudulentEmailWithRecipients,
    dependencies=[Depends(auth_scheme)]
)
async def get_email_recipients(
    email_id: uuid.UUID,
    session: AsyncSession = Depends(get_session)
):
    email = await get_email_with_recipients(email_id, session)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    return email

@router.post("/classify")
async def classify_and_store_email(
    data: EmailHTMLRequest,
    session: AsyncSession = Depends(get_session)
):
    try:
        result = await classify_email_html(data.html_body)

        new_email = await create_email_with_recipients(
            html_body=data.html_body,
            is_phishing=result.get("is_phishing", False),
            score=result.get("score", 0),
            reason=result.get("reason", "Clasificación por IA"),
            recipients=result.get("recipients", []),
            session=session
        )

        return {
            "email": new_email,
            "classification": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))