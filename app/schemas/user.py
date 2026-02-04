from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime

class UserRegister(BaseModel):
    pin: str = Field(..., min_length=4, max_length=20)
    default_currency: str = Field(default="KRW", max_length=3)

class UserLogin(BaseModel):
    user_id: UUID
    pin: str

class UserResponse(BaseModel):
    id: UUID
    default_currency: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenRefresh(BaseModel):
    refresh_token: str

class PinChange(BaseModel):
    old_pin: str
    new_pin: str = Field(..., min_length=4, max_length=20)
