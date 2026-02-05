from __future__ import annotations
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.budget import BudgetCreate, BudgetUpdate, BudgetResponse
from app.services.budget_service import BudgetService
from app.utils.security import get_current_user_id

router = APIRouter(prefix="/api/budgets", tags=["Budgets"])


@router.get("", response_model=list[BudgetResponse])
async def list_budgets(
    year_month: Optional[str] = Query(None, pattern=r"^\d{4}-\d{2}$"),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """예산 목록 조회"""
    service = BudgetService(db)
    return await service.list(user_id, year_month)


@router.get("/{year_month}", response_model=list[BudgetResponse])
async def get_budgets_by_month(
    year_month: str,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """특정 월 예산 조회"""
    service = BudgetService(db)
    return await service.get_by_month(user_id, year_month)


@router.post("", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED)
async def create_budget(
    data: BudgetCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """예산 설정"""
    service = BudgetService(db)
    return await service.create(user_id, data)


@router.put("/{budget_id}", response_model=BudgetResponse)
async def update_budget(
    budget_id: UUID,
    data: BudgetUpdate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """예산 수정"""
    service = BudgetService(db)
    return await service.update(user_id, budget_id, data)


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget(
    budget_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """예산 삭제"""
    service = BudgetService(db)
    await service.delete(user_id, budget_id)
