from datetime import date
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.report import (
    MonthlyTrendResponse, CategoryRatioResponse,
    BudgetVsActualResponse, AssetForecastResponse
)
from app.services.report_service import ReportService
from app.services.forecast_service import ForecastService
from app.utils.security import get_current_user_id

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/monthly-trend", response_model=MonthlyTrendResponse)
async def get_monthly_trend(
    months: int = Query(12, ge=1, le=24),
    base_currency: str = Query("KRW", max_length=3),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """월별 수입/지출 추이"""
    service = ReportService(db)
    return await service.get_monthly_trend(user_id, months, base_currency)


@router.get("/category-ratio", response_model=CategoryRatioResponse)
async def get_category_ratio(
    start_date: date,
    end_date: date,
    base_currency: str = Query("KRW", max_length=3),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """카테고리별 지출 비율"""
    service = ReportService(db)
    return await service.get_category_ratio(user_id, start_date, end_date, base_currency)


@router.get("/budget-vs-actual", response_model=BudgetVsActualResponse)
async def get_budget_vs_actual(
    year_month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),
    base_currency: str = Query("KRW", max_length=3),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """예산 대비 실제 지출"""
    service = ReportService(db)
    return await service.get_budget_vs_actual(user_id, year_month, base_currency)


@router.get("/asset-forecast", response_model=AssetForecastResponse)
async def get_asset_forecast(
    months: int = Query(12, ge=1, le=60),
    base_currency: str = Query("KRW", max_length=3),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """N월 후 자산 예측"""
    service = ForecastService(db)
    return await service.calculate_forecast(user_id, months, base_currency)
