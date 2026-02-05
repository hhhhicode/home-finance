from __future__ import annotations
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.currency import CurrencyResponse, CurrencyUpdate
from app.services.currency_service import CurrencyService

router = APIRouter(prefix="/api/currencies", tags=["Currencies"])


@router.get("", response_model=list[CurrencyResponse])
async def list_currencies(db: AsyncSession = Depends(get_db)):
    """지원 통화 목록"""
    service = CurrencyService(db)
    return await service.list()


@router.put("/{code}/rate", response_model=CurrencyResponse)
async def update_exchange_rate(
    code: str,
    data: CurrencyUpdate,
    db: AsyncSession = Depends(get_db)
):
    """환율 수동 업데이트"""
    service = CurrencyService(db)
    return await service.update_rate(code, data)
