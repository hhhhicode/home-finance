from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime, date
from decimal import Decimal
from typing import Optional
from app.schemas.category import CategoryType

class TransactionCreate(BaseModel):
    category_id: UUID
    type: CategoryType
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    currency_code: str = Field(..., max_length=3)
    date: date
    memo: Optional[str] = None
    is_fixed: bool = False

class TransactionUpdate(BaseModel):
    category_id: Optional[UUID] = None
    type: Optional[CategoryType] = None
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    currency_code: Optional[str] = Field(None, max_length=3)
    date: Optional[date] = None
    memo: Optional[str] = None
    is_fixed: Optional[bool] = None

class TransactionResponse(BaseModel):
    id: UUID
    user_id: UUID
    category_id: UUID
    type: CategoryType
    amount: Decimal
    currency_code: str
    date: date
    memo: Optional[str]
    is_fixed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TransactionFilter(BaseModel):
    type: Optional[CategoryType] = None
    category_id: Optional[UUID] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_fixed: Optional[bool] = None
    currency_code: Optional[str] = None
