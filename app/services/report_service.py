from __future__ import annotations
from uuid import UUID
from decimal import Decimal
from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func

from app.models.transaction import Transaction
from app.models.category import Category, CategoryType
from app.models.budget import Budget
from app.models.currency import Currency
from app.schemas.report import (
    MonthlyTrendResponse, MonthlyTrendItem,
    CategoryRatioResponse, CategoryRatioItem,
    BudgetVsActualResponse, BudgetVsActualItem
)
from app.utils.currency import convert_currency


class ReportService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_exchange_rates(self) -> dict[str, Decimal]:
        """환율 딕셔너리 조회"""
        result = await self.db.execute(select(Currency))
        return {c.code: c.exchange_rate for c in result.scalars().all()}

    async def get_monthly_trend(
        self,
        user_id: UUID,
        months: int = 12,
        base_currency: str = "KRW"
    ) -> MonthlyTrendResponse:
        """월별 수입/지출 추이"""
        rates = await self.get_exchange_rates()
        today = date.today()

        data: list[MonthlyTrendItem] = []

        for i in range(months - 1, -1, -1):
            # 해당 월 계산
            year = today.year
            month = today.month - i
            while month <= 0:
                month += 12
                year -= 1

            year_month = f"{year:04d}-{month:02d}"
            start_date = date(year, month, 1)
            if month == 12:
                end_date = date(year + 1, 1, 1)
            else:
                end_date = date(year, month + 1, 1)

            # 해당 월 거래 조회
            result = await self.db.execute(
                select(Transaction).where(
                    and_(
                        Transaction.user_id == user_id,
                        Transaction.date >= start_date,
                        Transaction.date < end_date
                    )
                )
            )
            transactions = result.scalars().all()

            income = Decimal("0")
            expense = Decimal("0")

            for t in transactions:
                converted = convert_currency(t.amount, t.currency_code, base_currency, rates)
                if t.type == CategoryType.INCOME:
                    income += converted
                else:
                    expense += converted

            data.append(MonthlyTrendItem(
                year_month=year_month,
                total_income=income.quantize(Decimal("0.01")),
                total_expense=expense.quantize(Decimal("0.01")),
                net=(income - expense).quantize(Decimal("0.01"))
            ))

        return MonthlyTrendResponse(base_currency=base_currency, data=data)

    async def get_category_ratio(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date,
        base_currency: str = "KRW"
    ) -> CategoryRatioResponse:
        """카테고리별 지출 비율"""
        rates = await self.get_exchange_rates()

        # 지출 거래 조회
        result = await self.db.execute(
            select(Transaction).where(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.type == CategoryType.EXPENSE,
                    Transaction.date >= start_date,
                    Transaction.date <= end_date
                )
            )
        )
        transactions = result.scalars().all()

        # 카테고리 조회
        cat_result = await self.db.execute(select(Category))
        categories = {c.id: c for c in cat_result.scalars().all()}

        # 카테고리별 집계
        category_totals: dict[UUID, Decimal] = {}
        total_expense = Decimal("0")

        for t in transactions:
            converted = convert_currency(t.amount, t.currency_code, base_currency, rates)
            total_expense += converted

            if t.category_id not in category_totals:
                category_totals[t.category_id] = Decimal("0")
            category_totals[t.category_id] += converted

        # 비율 계산
        data: list[CategoryRatioItem] = []
        for cat_id, amount in sorted(category_totals.items(), key=lambda x: x[1], reverse=True):
            category = categories.get(cat_id)
            percentage = float(amount / total_expense * 100) if total_expense > 0 else 0

            data.append(CategoryRatioItem(
                category_id=cat_id,
                category_name=category.name if category else "Unknown",
                amount=amount.quantize(Decimal("0.01")),
                percentage=round(percentage, 2)
            ))

        return CategoryRatioResponse(
            base_currency=base_currency,
            total_expense=total_expense.quantize(Decimal("0.01")),
            data=data
        )

    async def get_budget_vs_actual(
        self,
        user_id: UUID,
        year_month: str,
        base_currency: str = "KRW"
    ) -> BudgetVsActualResponse:
        """예산 대비 실제 지출"""
        rates = await self.get_exchange_rates()

        year, month = map(int, year_month.split('-'))
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)

        # 예산 조회
        budget_result = await self.db.execute(
            select(Budget).where(
                and_(Budget.user_id == user_id, Budget.year_month == year_month)
            )
        )
        budgets = {b.category_id: b for b in budget_result.scalars().all()}

        # 실제 지출 조회
        expense_result = await self.db.execute(
            select(Transaction).where(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.type == CategoryType.EXPENSE,
                    Transaction.date >= start_date,
                    Transaction.date < end_date
                )
            )
        )
        transactions = expense_result.scalars().all()

        # 카테고리 조회
        cat_result = await self.db.execute(select(Category))
        categories = {c.id: c for c in cat_result.scalars().all()}

        # 카테고리별 실제 지출 집계
        actual_by_category: dict[UUID | None, Decimal] = {}
        total_actual = Decimal("0")

        for t in transactions:
            converted = convert_currency(t.amount, t.currency_code, base_currency, rates)
            total_actual += converted

            if t.category_id not in actual_by_category:
                actual_by_category[t.category_id] = Decimal("0")
            actual_by_category[t.category_id] += converted

        # 총 예산
        total_budget_obj = budgets.get(None)
        total_budget_amount = Decimal("0")
        if total_budget_obj:
            total_budget_amount = convert_currency(
                total_budget_obj.amount, total_budget_obj.currency_code, base_currency, rates
            )

        total_diff = total_budget_amount - total_actual
        total_percentage = float(total_actual / total_budget_amount * 100) if total_budget_amount > 0 else 0

        total_budget = BudgetVsActualItem(
            category_id=None,
            category_name=None,
            budget_amount=total_budget_amount.quantize(Decimal("0.01")),
            actual_amount=total_actual.quantize(Decimal("0.01")),
            difference=total_diff.quantize(Decimal("0.01")),
            percentage_used=round(total_percentage, 2),
            is_over_budget=total_actual > total_budget_amount
        )

        # 카테고리별 비교
        by_category: list[BudgetVsActualItem] = []

        # 예산이 있는 모든 카테고리 처리
        all_cat_ids = set(budgets.keys()) | set(actual_by_category.keys())
        all_cat_ids.discard(None)  # 총 예산 제외

        for cat_id in all_cat_ids:
            budget_obj = budgets.get(cat_id)
            budget_amount = Decimal("0")
            if budget_obj:
                budget_amount = convert_currency(
                    budget_obj.amount, budget_obj.currency_code, base_currency, rates
                )

            actual = actual_by_category.get(cat_id, Decimal("0"))
            diff = budget_amount - actual
            percentage = float(actual / budget_amount * 100) if budget_amount > 0 else 0

            category = categories.get(cat_id)

            by_category.append(BudgetVsActualItem(
                category_id=cat_id,
                category_name=category.name if category else "Unknown",
                budget_amount=budget_amount.quantize(Decimal("0.01")),
                actual_amount=actual.quantize(Decimal("0.01")),
                difference=diff.quantize(Decimal("0.01")),
                percentage_used=round(percentage, 2),
                is_over_budget=actual > budget_amount and budget_amount > 0
            ))

        return BudgetVsActualResponse(
            year_month=year_month,
            base_currency=base_currency,
            total_budget=total_budget,
            by_category=sorted(by_category, key=lambda x: x.actual_amount, reverse=True)
        )
