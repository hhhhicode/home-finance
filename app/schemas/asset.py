from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from decimal import Decimal
from typing import Optional
from enum import Enum

class AssetType(str, Enum):
    CASH = "CASH"
    STOCK = "STOCK"
    OTHER = "OTHER"

class AssetCreate(BaseModel):
    name: str = Field(..., max_length=100)
    type: AssetType
    current_value: Decimal = Field(..., decimal_places=2)
    currency_code: str = Field(..., max_length=3)
    annual_rate: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    memo: Optional[str] = None

class AssetUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    type: Optional[AssetType] = None
    current_value: Optional[Decimal] = Field(None, decimal_places=2)
    currency_code: Optional[str] = Field(None, max_length=3)
    annual_rate: Optional[Decimal] = Field(None, decimal_places=2)
    memo: Optional[str] = None

class AssetResponse(BaseModel):
    id: UUID
    user_id: UUID
    name: str
    type: AssetType
    current_value: Decimal
    currency_code: str
    annual_rate: Decimal
    memo: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AssetSummary(BaseModel):
    total_value: Decimal
    base_currency: str
    by_type: dict[AssetType, Decimal]
    by_currency: dict[str, Decimal]
