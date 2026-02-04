from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from decimal import Decimal
from typing import Optional

class BudgetCreate(BaseModel):
    category_id: Optional[UUID] = None  # None = 총 예산
    year_month: str = Field(..., pattern=r"^\d{4}-\d{2}$")
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    currency_code: str = Field(..., max_length=3)

class BudgetUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    currency_code: Optional[str] = Field(None, max_length=3)

class BudgetResponse(BaseModel):
    id: UUID
    user_id: UUID
    category_id: Optional[UUID]
    year_month: str
    amount: Decimal
    currency_code: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
