from __future__ import annotations
from uuid import UUID
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from fastapi import HTTPException, status

from app.models.budget import Budget
from app.schemas.budget import BudgetCreate, BudgetUpdate


class BudgetService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: UUID, data: BudgetCreate) -> Budget:
        """예산 설정"""
        # 중복 체크
        existing = await self.db.execute(
            select(Budget).where(
                and_(
                    Budget.user_id == user_id,
                    Budget.year_month == data.year_month,
                    Budget.category_id == data.category_id
                )
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Budget already exists for this month and category"
            )

        budget = Budget(
            user_id=user_id,
            category_id=data.category_id,
            year_month=data.year_month,
            amount=data.amount,
            currency_code=data.currency_code
        )
        self.db.add(budget)
        await self.db.commit()
        await self.db.refresh(budget)
        return budget

    async def get(self, user_id: UUID, budget_id: UUID) -> Budget:
        """예산 상세 조회"""
        result = await self.db.execute(
            select(Budget).where(
                and_(Budget.id == budget_id, Budget.user_id == user_id)
            )
        )
        budget = result.scalar_one_or_none()

        if not budget:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Budget not found"
            )

        return budget

    async def list(self, user_id: UUID, year_month: str = None) -> list[Budget]:
        """예산 목록 조회"""
        query = select(Budget).where(Budget.user_id == user_id)

        if year_month:
            query = query.where(Budget.year_month == year_month)

        result = await self.db.execute(query.order_by(Budget.year_month.desc()))
        return list(result.scalars().all())

    async def get_by_month(self, user_id: UUID, year_month: str) -> list[Budget]:
        """특정 월 예산 조회"""
        result = await self.db.execute(
            select(Budget).where(
                and_(Budget.user_id == user_id, Budget.year_month == year_month)
            )
        )
        return list(result.scalars().all())

    async def get_total_budget(self, user_id: UUID, year_month: str) -> Budget | None:
        """월 총 예산 조회 (category_id가 null인 것)"""
        result = await self.db.execute(
            select(Budget).where(
                and_(
                    Budget.user_id == user_id,
                    Budget.year_month == year_month,
                    Budget.category_id.is_(None)
                )
            )
        )
        return result.scalar_one_or_none()

    async def update(self, user_id: UUID, budget_id: UUID, data: BudgetUpdate) -> Budget:
        """예산 수정"""
        budget = await self.get(user_id, budget_id)

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(budget, field, value)

        await self.db.commit()
        await self.db.refresh(budget)
        return budget

    async def delete(self, user_id: UUID, budget_id: UUID) -> bool:
        """예산 삭제"""
        budget = await self.get(user_id, budget_id)
        await self.db.delete(budget)
        await self.db.commit()
        return True
