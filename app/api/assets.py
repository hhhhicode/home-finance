from __future__ import annotations
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.asset import AssetCreate, AssetUpdate, AssetResponse, AssetSummary
from app.services.asset_service import AssetService
from app.utils.security import get_current_user_id

router = APIRouter(prefix="/api/assets", tags=["Assets"])


@router.get("", response_model=list[AssetResponse])
async def list_assets(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """자산 목록 조회"""
    service = AssetService(db)
    return await service.list(user_id)


@router.get("/summary", response_model=AssetSummary)
async def get_asset_summary(
    base_currency: str = Query("KRW", max_length=3),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """자산 총계 요약"""
    service = AssetService(db)
    return await service.get_summary(user_id, base_currency)


@router.get("/{asset_id}", response_model=AssetResponse)
async def get_asset(
    asset_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """자산 상세 조회"""
    service = AssetService(db)
    return await service.get(user_id, asset_id)


@router.post("", response_model=AssetResponse, status_code=status.HTTP_201_CREATED)
async def create_asset(
    data: AssetCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """자산 등록"""
    service = AssetService(db)
    return await service.create(user_id, data)


@router.put("/{asset_id}", response_model=AssetResponse)
async def update_asset(
    asset_id: UUID,
    data: AssetUpdate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """자산 수정"""
    service = AssetService(db)
    return await service.update(user_id, asset_id, data)


@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_asset(
    asset_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """자산 삭제"""
    service = AssetService(db)
    await service.delete(user_id, asset_id)
