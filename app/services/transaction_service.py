from __future__ import annotations
from uuid import UUID
from datetime import date
from typing import Optional
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from fastapi import HTTPException, status

from app.models.transaction import Transaction
from app.models.category import CategoryType
from app.schemas.transaction import TransactionCreate, TransactionUpdate, TransactionFilter


class TransactionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: UUID, data: TransactionCreate) -> Transaction:
        """거래 생성"""
        transaction = Transaction(
            user_id=user_id,
            category_id=data.category_id,
            type=data.type,
            amount=data.amount,
            currency_code=data.currency_code,
            date=data.date,
            memo=data.memo,
            is_fixed=data.is_fixed
        )
        self.db.add(transaction)
        await self.db.commit()
        await self.db.refresh(transaction)
        return transaction

    async def get(self, user_id: UUID, transaction_id: UUID) -> Transaction:
        """거래 상세 조회"""
        result = await self.db.execute(
            select(Transaction).where(
                and_(Transaction.id == transaction_id, Transaction.user_id == user_id)
            )
        )
        transaction = result.scalar_one_or_none()

        if not transaction:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Transaction not found"
            )

        return transaction

    async def list(
        self,
        user_id: UUID,
        filters: TransactionFilter,
        skip: int = 0,
        limit: int = 50
    ) -> tuple[list[Transaction], int]:
        """거래 목록 조회 (필터, 페이징)"""
        query = select(Transaction).where(Transaction.user_id == user_id)
        count_query = select(func.count(Transaction.id)).where(Transaction.user_id == user_id)

        # 필터 적용
        if filters.type:
            query = query.where(Transaction.type == filters.type)
            count_query = count_query.where(Transaction.type == filters.type)

        if filters.category_id:
            query = query.where(Transaction.category_id == filters.category_id)
            count_query = count_query.where(Transaction.category_id == filters.category_id)

        if filters.start_date:
            query = query.where(Transaction.date >= filters.start_date)
            count_query = count_query.where(Transaction.date >= filters.start_date)

        if filters.end_date:
            query = query.where(Transaction.date <= filters.end_date)
            count_query = count_query.where(Transaction.date <= filters.end_date)

        if filters.is_fixed is not None:
            query = query.where(Transaction.is_fixed == filters.is_fixed)
            count_query = count_query.where(Transaction.is_fixed == filters.is_fixed)

        if filters.currency_code:
            query = query.where(Transaction.currency_code == filters.currency_code)
            count_query = count_query.where(Transaction.currency_code == filters.currency_code)

        # 정렬 및 페이징
        query = query.order_by(Transaction.date.desc()).offset(skip).limit(limit)

        result = await self.db.execute(query)
        transactions = list(result.scalars().all())

        count_result = await self.db.execute(count_query)
        total = count_result.scalar()

        return transactions, total

    async def update(self, user_id: UUID, transaction_id: UUID, data: TransactionUpdate) -> Transaction:
        """거래 수정"""
        transaction = await self.get(user_id, transaction_id)

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(transaction, field, value)

        await self.db.commit()
        await self.db.refresh(transaction)
        return transaction

    async def delete(self, user_id: UUID, transaction_id: UUID) -> bool:
        """거래 삭제"""
        transaction = await self.get(user_id, transaction_id)
        await self.db.delete(transaction)
        await self.db.commit()
        return True

    async def get_fixed_transactions(self, user_id: UUID, type: Optional[CategoryType] = None) -> list[Transaction]:
        """고정 거래 목록 조회"""
        query = select(Transaction).where(
            and_(Transaction.user_id == user_id, Transaction.is_fixed == True)
        )

        if type:
            query = query.where(Transaction.type == type)

        result = await self.db.execute(query.order_by(Transaction.date.desc()))
        return list(result.scalars().all())

    async def get_monthly_totals(
        self,
        user_id: UUID,
        year_month: str,
        type: Optional[CategoryType] = None
    ) -> Decimal:
        """월별 합계 조회"""
        year, month = map(int, year_month.split('-'))
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)

        query = select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            and_(
                Transaction.user_id == user_id,
                Transaction.date >= start_date,
                Transaction.date < end_date
            )
        )

        if type:
            query = query.where(Transaction.type == type)

        result = await self.db.execute(query)
        return result.scalar() or Decimal("0")
