from pydantic import BaseModel, EmailStr
import uuid
from datetime import datetime
from typing import Optional, List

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
    recipients: List[RecipientNested]

    class Config:
        from_attributes = True