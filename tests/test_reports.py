import pytest
from datetime import date, timedelta
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_monthly_trend(client: AsyncClient, auth_headers):
    """월별 추이 테스트"""
    response = await client.get(
        "/api/reports/monthly-trend",
        params={"months": 6, "base_currency": "KRW"},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert data["base_currency"] == "KRW"


@pytest.mark.asyncio
async def test_category_ratio(client: AsyncClient, auth_headers):
    """카테고리별 비율 테스트"""
    today = date.today()
    start = today - timedelta(days=30)

    response = await client.get(
        "/api/reports/category-ratio",
        params={
            "start_date": str(start),
            "end_date": str(today),
            "base_currency": "KRW"
        },
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_expense" in data


@pytest.mark.asyncio
async def test_budget_vs_actual(
    client: AsyncClient,
    auth_headers,
    test_currencies
):
    """예산 대비 실제 테스트"""
    response = await client.get(
        "/api/reports/budget-vs-actual",
        params={"year_month": "2026-02", "base_currency": "KRW"},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_budget" in data


@pytest.mark.asyncio
async def test_asset_forecast(client: AsyncClient, auth_headers):
    """자산 예측 테스트"""
    response = await client.get(
        "/api/reports/asset-forecast",
        params={"months": 12, "base_currency": "KRW"},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "forecasts" in data
    assert data["forecast_months"] == 12
