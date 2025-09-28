from pydantic import BaseModel
import uuid
from datetime import datetime

class FraudulentEmailRecipientCreate(BaseModel):
    email_id: uuid.UUID
    recipient_id: uuid.UUID

class FraudulentEmailRecipientRead(BaseModel):
    id: uuid.UUID
    email_id: uuid.UUID
    recipient_id: uuid.UUID
    delivered_at: datetime

    class Config:
        from_attributes = True