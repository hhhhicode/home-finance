from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional
from enum import Enum

class CategoryType(str, Enum):
    INCOME = "INCOME"
    EXPENSE = "EXPENSE"

class CategoryCreate(BaseModel):
    name: str = Field(..., max_length=50)
    type: CategoryType
    icon: Optional[str] = Field(None, max_length=50)

class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=50)
    icon: Optional[str] = Field(None, max_length=50)

class CategoryResponse(BaseModel):
    id: UUID
    user_id: Optional[UUID]
    name: str
    type: CategoryType
    is_system: bool
    icon: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
