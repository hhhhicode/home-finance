from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal

class CurrencyCreate(BaseModel):
    code: str = Field(..., max_length=3)
    name: str = Field(..., max_length=50)
    symbol: str = Field(..., max_length=5)
    exchange_rate: Decimal = Field(..., decimal_places=4)

class CurrencyUpdate(BaseModel):
    exchange_rate: Decimal = Field(..., decimal_places=4)

class CurrencyResponse(BaseModel):
    code: str
    name: str
    symbol: str
    exchange_rate: Decimal
    updated_at: datetime

    class Config:
        from_attributes = True
