from pydantic import BaseModel
from decimal import Decimal
from typing import Optional
from uuid import UUID

class MonthlyTrendItem(BaseModel):
    year_month: str
    total_income: Decimal
    total_expense: Decimal
    net: Decimal

class MonthlyTrendResponse(BaseModel):
    base_currency: str
    data: list[MonthlyTrendItem]

class CategoryRatioItem(BaseModel):
    category_id: UUID
    category_name: str
    amount: Decimal
    percentage: float

class CategoryRatioResponse(BaseModel):
    base_currency: str
    total_expense: Decimal
    data: list[CategoryRatioItem]

class BudgetVsActualItem(BaseModel):
    category_id: Optional[UUID]
    category_name: Optional[str]
    budget_amount: Decimal
    actual_amount: Decimal
    difference: Decimal
    percentage_used: float
    is_over_budget: bool

class BudgetVsActualResponse(BaseModel):
    year_month: str
    base_currency: str
    total_budget: BudgetVsActualItem
    by_category: list[BudgetVsActualItem]

class MonthlyForecast(BaseModel):
    month: int
    projected_assets: Decimal

class AssetForecastResponse(BaseModel):
    base_currency: str
    current_total_assets: Decimal
    forecast_months: int
    monthly_fixed_income: Decimal
    monthly_fixed_expense: Decimal
    monthly_avg_variable_expense: Decimal
    forecasts: list[MonthlyForecast]
