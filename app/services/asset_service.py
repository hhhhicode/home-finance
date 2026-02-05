from __future__ import annotations
from uuid import UUID
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from fastapi import HTTPException, status

from app.models.asset import Asset, AssetType
from app.models.currency import Currency
from app.schemas.asset import AssetCreate, AssetUpdate, AssetSummary
from app.utils.currency import convert_currency


class AssetService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: UUID, data: AssetCreate) -> Asset:
        """자산 생성"""
        asset = Asset(
            user_id=user_id,
            name=data.name,
            type=data.type,
            current_value=data.current_value,
            currency_code=data.currency_code,
            annual_rate=data.annual_rate,
            memo=data.memo
        )
        self.db.add(asset)
        await self.db.commit()
        await self.db.refresh(asset)
        return asset

    async def get(self, user_id: UUID, asset_id: UUID) -> Asset:
        """자산 상세 조회"""
        result = await self.db.execute(
            select(Asset).where(
                and_(Asset.id == asset_id, Asset.user_id == user_id)
            )
        )
        asset = result.scalar_one_or_none()

        if not asset:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Asset not found"
            )

        return asset

    async def list(self, user_id: UUID) -> list[Asset]:
        """자산 목록 조회"""
        result = await self.db.execute(
            select(Asset).where(Asset.user_id == user_id).order_by(Asset.created_at.desc())
        )
        return list(result.scalars().all())

    async def update(self, user_id: UUID, asset_id: UUID, data: AssetUpdate) -> Asset:
        """자산 수정"""
        asset = await self.get(user_id, asset_id)

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(asset, field, value)

        await self.db.commit()
        await self.db.refresh(asset)
        return asset

    async def delete(self, user_id: UUID, asset_id: UUID) -> bool:
        """자산 삭제"""
        asset = await self.get(user_id, asset_id)
        await self.db.delete(asset)
        await self.db.commit()
        return True

    async def get_summary(self, user_id: UUID, base_currency: str = "KRW") -> AssetSummary:
        """자산 총계 요약"""
        assets = await self.list(user_id)

        # 환율 조회
        result = await self.db.execute(select(Currency))
        currencies = {c.code: c.exchange_rate for c in result.scalars().all()}

        total_value = Decimal("0")
        by_type: dict[AssetType, Decimal] = {}
        by_currency: dict[str, Decimal] = {}

        for asset in assets:
            # 기준 통화로 변환
            converted_value = convert_currency(
                asset.current_value,
                asset.currency_code,
                base_currency,
                currencies
            )

            total_value += converted_value

            # 유형별 집계
            if asset.type not in by_type:
                by_type[asset.type] = Decimal("0")
            by_type[asset.type] += converted_value

            # 통화별 집계 (원본 통화 기준)
            if asset.currency_code not in by_currency:
                by_currency[asset.currency_code] = Decimal("0")
            by_currency[asset.currency_code] += asset.current_value

        return AssetSummary(
            total_value=total_value,
            base_currency=base_currency,
            by_type=by_type,
            by_currency=by_currency
        )
