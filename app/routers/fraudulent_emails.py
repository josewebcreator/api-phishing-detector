from fastapi import APIRouter, Depends, HTTPException, Request, Body
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
import uuid
import base64
from email import message_from_string
from email.utils import parseaddr
from typing import Optional, List, Any
import logging
import json

from app.core.db import get_session
from app.controllers.fraudulent_emails_controller import (
    create_email_with_recipients,
    get_email_with_recipients,
)
from app.views.fraudulent_emails import FraudulentEmailWithRecipients
from app.services.gemini_service import classify_email_html

logger = logging.getLogger("app")
router = APIRouter(prefix="/emails", tags=["fraudulent_emails"])

class EmailHTMLRequest(BaseModel):
    html_body: Optional[str] = None
    text_body: Optional[str] = None
    html_body_b64: Optional[str] = None
    raw_message: Optional[str] = None
    sender_email: Optional[str] = None
    subject: Optional[str] = None
    message_id: Optional[str] = None
    recipients: Optional[List[Any]] = None

def extract_from_raw(raw: str) -> dict:
    try:
        msg = message_from_string(raw)
        name, addr = parseaddr(msg.get("From", "") or "")
        return {
            "sender_email": addr or None,
            "message_id": msg.get("Message-ID"),
            "subject": msg.get("Subject"),
        }
    except Exception:
        return {"sender_email": None, "message_id": None, "subject": None}

@router.post("/classify")
async def classify_and_store_email(
    request: Request,
    payload: dict = Body(...),                     # parse raw JSON once here
    session: AsyncSession = Depends(get_session),
):
    try:
        # payload es el JSON recibido; log para depuración
        logger.debug("RAW REQUEST JSON: %s", payload)

        # construir el modelo a partir del JSON (evita validación 422 externa)
        data = EmailHTMLRequest.parse_obj(payload)

        # decodificar base64 si viene
        if payload.get("html_body_b64"):
            try:
                data.html_body = base64.b64decode(payload["html_body_b64"]).decode("utf-8", errors="replace")
            except Exception:
                logger.exception("Error decoding html_body_b64")
        if payload.get("raw_message_b64"):
            try:
                data.raw_message = base64.b64decode(payload["raw_message_b64"]).decode("utf-8", errors="replace")
            except Exception:
                logger.exception("Error decoding raw_message_b64")

        # asegurar html_body (fallback text_body -> raw_message)
        html_body = data.html_body or (data.text_body and data.text_body.replace("\n", "<br />")) or ""
        if not html_body and data.raw_message:
            parts = data.raw_message.split("\r\n\r\n", 1)
            html_body = parts[1] if len(parts) > 1 else data.raw_message

        logger.debug("USING html_body length: %s", len(html_body or ""))
        logger.debug("RECEIVED sender_email (from payload): %s", data.sender_email)

        # llamar al clasificador
        result = await classify_email_html(html_body or "")

        # priorizar sender/subject/message_id (classifier -> payload -> raw extraction)
        sender = result.get("sender_email") or data.sender_email
        message_id = result.get("message_id") or data.message_id
        subject = result.get("subject") or data.subject

        if not sender and data.raw_message:
            hdrs = extract_from_raw(data.raw_message)
            sender = sender or hdrs.get("sender_email")
            message_id = message_id or hdrs.get("message_id")
            subject = subject or hdrs.get("subject")

        recipients = result.get("recipients") or (data.recipients or [])

        logger.info(
            "FINAL_PAYLOAD_TO_CREATE html_body_len=%s sender=%s subject=%s message_id=%s recipients=%s",
            len(html_body or ""),
            sender,
            subject,
            message_id,
            recipients,
        )

        new_email = await create_email_with_recipients(
            html_body=html_body or "",
            is_phishing=result.get("is_phishing", False),
            score=result.get("score", 0),
            reason=result.get("reason", "Clasificación por IA"),
            recipients=recipients,
            session=session,
            subject=subject,
            sender_email=sender,
            message_id=message_id,
        )

        logger.info("CREATED EMAIL id=%s sender_in_db=%s", getattr(new_email, "email_id", None), getattr(new_email, "sender_email", None))
        return {"email": new_email, "classification": result}
    except Exception as e:
        logger.exception("Error in /emails/classify")
        raise HTTPException(status_code=500, detail=str(e))