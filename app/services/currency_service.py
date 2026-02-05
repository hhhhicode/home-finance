from __future__ import annotations
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status

from app.models.currency import Currency
from app.schemas.currency import CurrencyUpdate


class CurrencyService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list(self) -> list[Currency]:
        """통화 목록 조회"""
        result = await self.db.execute(select(Currency).order_by(Currency.code))
        return list(result.scalars().all())

    async def get(self, code: str) -> Currency:
        """통화 상세 조회"""
        result = await self.db.execute(
            select(Currency).where(Currency.code == code)
        )
        currency = result.scalar_one_or_none()

        if not currency:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Currency not found"
            )

        return currency

    async def update_rate(self, code: str, data: CurrencyUpdate) -> Currency:
        """환율 업데이트"""
        currency = await self.get(code)
        currency.exchange_rate = data.exchange_rate
        await self.db.commit()
        await self.db.refresh(currency)
        return currency

    async def get_rates_dict(self) -> dict[str, Decimal]:
        """환율 딕셔너리 반환"""
        currencies = await self.list()
        return {c.code: c.exchange_rate for c in currencies}
