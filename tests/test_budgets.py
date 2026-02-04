import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_budget(
    client: AsyncClient,
    auth_headers,
    test_categories,
    test_currencies
):
    """예산 생성 테스트"""
    response = await client.post(
        "/api/budgets",
        json={
            "category_id": str(test_categories[1].id),
            "year_month": "2026-02",
            "amount": "500000.00",
            "currency_code": "KRW"
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["year_month"] == "2026-02"


@pytest.mark.asyncio
async def test_create_total_budget(
    client: AsyncClient,
    auth_headers,
    test_currencies
):
    """총 예산 생성 테스트"""
    response = await client.post(
        "/api/budgets",
        json={
            "category_id": None,
            "year_month": "2026-02",
            "amount": "3000000.00",
            "currency_code": "KRW"
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["category_id"] is None


@pytest.mark.asyncio
async def test_get_budgets_by_month(
    client: AsyncClient,
    auth_headers,
    test_currencies
):
    """월별 예산 조회 테스트"""
    # 예산 생성
    await client.post(
        "/api/budgets",
        json={
            "year_month": "2026-03",
            "amount": "2000000.00",
            "currency_code": "KRW"
        },
        headers=auth_headers
    )

    response = await client.get(
        "/api/budgets/2026-03",
        headers=auth_headers
    )
    assert response.status_code == 200
