from __future__ import annotations
from uuid import UUID
from decimal import Decimal
from datetime import date, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func

from app.models.asset import Asset
from app.models.transaction import Transaction
from app.models.category import CategoryType
from app.models.currency import Currency
from app.schemas.report import AssetForecastResponse, MonthlyForecast
from app.utils.currency import convert_currency


class ForecastService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_exchange_rates(self) -> dict[str, Decimal]:
        """환율 딕셔너리 조회"""
        result = await self.db.execute(select(Currency))
        return {c.code: c.exchange_rate for c in result.scalars().all()}

    async def get_total_assets(self, user_id: UUID, base_currency: str) -> tuple[Decimal, list[Asset]]:
        """총 자산 조회 및 자산 목록 반환"""
        result = await self.db.execute(
            select(Asset).where(Asset.user_id == user_id)
        )
        assets = list(result.scalars().all())
        rates = await self.get_exchange_rates()

        total = Decimal("0")
        for asset in assets:
            converted = convert_currency(
                asset.current_value, asset.currency_code, base_currency, rates
            )
            total += converted

        return total, assets

    async def get_fixed_income(self, user_id: UUID, base_currency: str) -> Decimal:
        """월 고정 수입 합계"""
        result = await self.db.execute(
            select(Transaction).where(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.is_fixed == True,
                    Transaction.type == CategoryType.INCOME
                )
            )
        )
        transactions = result.scalars().all()
        rates = await self.get_exchange_rates()

        total = Decimal("0")
        for t in transactions:
            converted = convert_currency(t.amount, t.currency_code, base_currency, rates)
            total += converted

        return total

    async def get_fixed_expense(self, user_id: UUID, base_currency: str) -> Decimal:
        """월 고정 지출 합계"""
        result = await self.db.execute(
            select(Transaction).where(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.is_fixed == True,
                    Transaction.type == CategoryType.EXPENSE
                )
            )
        )
        transactions = result.scalars().all()
        rates = await self.get_exchange_rates()

        total = Decimal("0")
        for t in transactions:
            converted = convert_currency(t.amount, t.currency_code, base_currency, rates)
            total += converted

        return total

    async def get_avg_variable_expense(self, user_id: UUID, base_currency: str, months: int = 6) -> Decimal:
        """최근 N개월 평균 변동 지출 (고정 지출 제외)"""
        end_date = date.today()
        start_date = end_date - timedelta(days=months * 30)

        result = await self.db.execute(
            select(Transaction).where(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.is_fixed == False,
                    Transaction.type == CategoryType.EXPENSE,
                    Transaction.date >= start_date,
                    Transaction.date <= end_date
                )
            )
        )
        transactions = result.scalars().all()
        rates = await self.get_exchange_rates()

        if not transactions:
            return Decimal("0")

        total = Decimal("0")
        for t in transactions:
            converted = convert_currency(t.amount, t.currency_code, base_currency, rates)
            total += converted

        return (total / months).quantize(Decimal("0.01"))

    async def calculate_forecast(
        self,
        user_id: UUID,
        months: int,
        base_currency: str = "KRW"
    ) -> AssetForecastResponse:
        """N월 후 자산 예측"""
        rates = await self.get_exchange_rates()

        # 현재 총 자산 및 자산 목록
        current_total, assets = await self.get_total_assets(user_id, base_currency)

        # 월 고정 수입/지출
        fixed_income = await self.get_fixed_income(user_id, base_currency)
        fixed_expense = await self.get_fixed_expense(user_id, base_currency)

        # 평균 변동 지출
        avg_variable_expense = await self.get_avg_variable_expense(user_id, base_currency)

        # 월별 예측 계산
        forecasts: list[MonthlyForecast] = []

        for month in range(1, months + 1):
            # 각 자산의 복리 성장 계산
            asset_value = Decimal("0")
            for asset in assets:
                monthly_rate = asset.annual_rate / Decimal("12") / Decimal("100")
                future_value = asset.current_value * ((1 + monthly_rate) ** month)
                converted = convert_currency(future_value, asset.currency_code, base_currency, rates)
                asset_value += converted

            # 누적 현금 흐름
            cash_flow = (fixed_income - fixed_expense - avg_variable_expense) * month

            projected = (asset_value + cash_flow).quantize(Decimal("0.01"))
            forecasts.append(MonthlyForecast(month=month, projected_assets=projected))

        return AssetForecastResponse(
            base_currency=base_currency,
            current_total_assets=current_total,
            forecast_months=months,
            monthly_fixed_income=fixed_income,
            monthly_fixed_expense=fixed_expense,
            monthly_avg_variable_expense=avg_variable_expense,
            forecasts=forecasts
        )
