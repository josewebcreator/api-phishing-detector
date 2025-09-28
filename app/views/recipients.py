from pydantic import BaseModel, EmailStr
import uuid
from datetime import datetime

class RecipientCreate(BaseModel):
    email_address: EmailStr
    is_internal: bool = False

class RecipientRead(BaseModel):
    recipient_id: uuid.UUID
    email_address: EmailStr
    is_internal: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True