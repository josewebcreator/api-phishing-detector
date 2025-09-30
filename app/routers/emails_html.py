from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
import uuid
from typing import Optional

from app.core.db import get_session
from app.controllers.fraudulent_emails_controller import (
    create_email_with_recipients,
    get_email_with_recipients,
)
from app.views.fraudulent_emails import FraudulentEmailWithRecipients
from app.services.gemini_service import classify_email_html
from email import message_from_string
from email.utils import parseaddr

router = APIRouter(prefix="/emails", tags=["fraudulent_emails"])

# Request definition (accepta metadatos opcionales y raw_message)
class EmailHTMLRequest(BaseModel):
    html_body: str
    raw_message: Optional[str] = None
    sender_email: Optional[str] = None
    subject: Optional[str] = None
    message_id: Optional[str] = None

def extract_headers_from_raw(raw_message: str):
    try:
        msg = message_from_string(raw_message)
        name, addr = parseaddr(msg.get("From", "") or "")
        return {
            "sender_email": addr or None,
            "message_id": msg.get("Message-ID"),
            "subject": msg.get("Subject"),
        }
    except Exception:
        return {"sender_email": None, "message_id": None, "subject": None}

@router.get(
    "/{email_id}/recipients",
    response_model=FraudulentEmailWithRecipients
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

        # Prioriza: resultado del clasificador -> payload explícito -> extracción raw_message
        sender = result.get("sender_email") or data.sender_email
        message_id = result.get("message_id") or data.message_id
        subject = result.get("subject") or data.subject

        if not (sender and message_id and subject) and data.raw_message:
            hdrs = extract_headers_from_raw(data.raw_message)
            sender = sender or hdrs.get("sender_email")
            message_id = message_id or hdrs.get("message_id")
            subject = subject or hdrs.get("subject")

        new_email = await create_email_with_recipients(
            html_body=data.html_body,
            is_phishing=result.get("is_phishing", False),
            score=result.get("score", 0),
            reason=result.get("reason", "Clasificación por IA"),
            recipients=result.get("recipients", []),
            session=session,
            subject=subject,
            sender_email=sender,
            message_id=message_id,
        )

        return {
            "email": new_email,
            "classification": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))