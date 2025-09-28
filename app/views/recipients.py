import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr
from typing import Optional

class RecipientCreate(BaseModel):
    email_address: EmailStr
    is_internal: Optional[bool] = False

class RecipientRead(BaseModel):
    recipient_id: uuid.UUID
    email_address: EmailStr
    created_at: datetime
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    is_active: bool
    is_internal: bool

    class Config:
        from_attributes = True