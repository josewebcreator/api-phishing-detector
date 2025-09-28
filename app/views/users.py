from pydantic import BaseModel, EmailStr
import uuid
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserRead(BaseModel):
    user_id: uuid.UUID
    email: EmailStr
    status: bool
    created_at: datetime

    class Config:
        from_attributes = True