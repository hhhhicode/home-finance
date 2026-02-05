from __future__ import annotations
from typing import Optional
from uuid import UUID
from datetime import date
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.transaction import (
    TransactionCreate, TransactionUpdate, TransactionResponse, TransactionFilter
)
from app.schemas.category import CategoryType
from app.services.transaction_service import TransactionService
from app.utils.security import get_current_user_id

router = APIRouter(prefix="/api/transactions", tags=["Transactions"])


@router.get("", response_model=dict)
async def list_transactions(
    type: Optional[CategoryType] = None,
    category_id: Optional[UUID] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    is_fixed: Optional[bool] = None,
    currency_code: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """거래 목록 조회 (필터, 페이징)"""
    filters = TransactionFilter(
        type=type,
        category_id=category_id,
        start_date=start_date,
        end_date=end_date,
        is_fixed=is_fixed,
        currency_code=currency_code
    )

    service = TransactionService(db)
    transactions, total = await service.list(user_id, filters, skip, limit)

    return {
        "items": [TransactionResponse.model_validate(t) for t in transactions],
        "total": total,
        "skip": skip,
        "limit": limit
    }


@router.get("/fixed", response_model=list[TransactionResponse])
async def list_fixed_transactions(
    type: Optional[CategoryType] = None,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """고정 거래 목록 조회"""
    service = TransactionService(db)
    transactions = await service.get_fixed_transactions(user_id, type)
    return transactions


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """거래 상세 조회"""
    service = TransactionService(db)
    return await service.get(user_id, transaction_id)


@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    data: TransactionCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """거래 등록"""
    service = TransactionService(db)
    return await service.create(user_id, data)


@router.put("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
    transaction_id: UUID,
    data: TransactionUpdate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """거래 수정"""
    service = TransactionService(db)
    return await service.update(user_id, transaction_id, data)


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(
    transaction_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """거래 삭제"""
    service = TransactionService(db)
    await service.delete(user_id, transaction_id)
