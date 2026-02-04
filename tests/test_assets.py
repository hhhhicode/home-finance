import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_asset(client: AsyncClient, auth_headers, test_currencies):
    """자산 생성 테스트"""
    response = await client.post(
        "/api/assets",
        json={
            "name": "비상금 통장",
            "type": "CASH",
            "current_value": "10000000.00",
            "currency_code": "KRW",
            "annual_rate": "2.50",
            "memo": "비상시 사용"
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "비상금 통장"
    assert data["type"] == "CASH"


@pytest.mark.asyncio
async def test_list_assets(client: AsyncClient, auth_headers, test_currencies):
    """자산 목록 조회 테스트"""
    # 자산 생성
    await client.post(
        "/api/assets",
        json={
            "name": "주식 계좌",
            "type": "STOCK",
            "current_value": "50000000.00",
            "currency_code": "KRW",
            "annual_rate": "8.00"
        },
        headers=auth_headers
    )

    response = await client.get("/api/assets", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1


@pytest.mark.asyncio
async def test_asset_summary(client: AsyncClient, auth_headers, test_currencies):
    """자산 요약 테스트"""
    # 여러 자산 생성
    await client.post(
        "/api/assets",
        json={
            "name": "예금",
            "type": "CASH",
            "current_value": "20000000.00",
            "currency_code": "KRW",
            "annual_rate": "3.00"
        },
        headers=auth_headers
    )

    response = await client.get(
        "/api/assets/summary",
        params={"base_currency": "KRW"},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_value" in data
    assert "by_type" in data
