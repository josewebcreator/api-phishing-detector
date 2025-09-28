from pydantic import BaseModel, EmailStr
import uuid
from datetime import datetime
from typing import Optional, List
from app.views.recipients import RecipientRead

class RecipientNested(BaseModel):
    recipient_id: uuid.UUID
    email_address: EmailStr
    is_internal: bool
    is_active: bool

    class Config:
        from_attributes = True

class FraudulentEmailWithRecipients(BaseModel):
    email_id: uuid.UUID
    message_id: Optional[str]
    subject: str
    sender_email: EmailStr
    body: Optional[str]
    phishing_score: Optional[float]
    is_phishing: bool
    detected_at: datetime
    recipients: List[RecipientRead]

    class Config:
        from_attributes = True

class FraudulentEmailCreate(BaseModel):
    message_id: Optional[str] = None
    subject: Optional[str] = None
    sender_email: Optional[EmailStr] = None
    body: Optional[str] = None

class FraudulentEmailRead(BaseModel):
    email_id: uuid.UUID
    message_id: Optional[str] = None
    subject: Optional[str] = None
    sender_email: Optional[EmailStr] = None
    body: Optional[str] = None
    phishing_score: Optional[float] = None
    is_phishing: bool
    detected_at: datetime

    class Config:
        from_attributes = True
