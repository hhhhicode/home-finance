import pytest
from datetime import date
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_transaction(
    client: AsyncClient,
    auth_headers,
    test_categories,
    test_currencies
):
    """거래 생성 테스트"""
    category = test_categories[1]  # 식비 (EXPENSE)

    response = await client.post(
        "/api/transactions",
        json={
            "category_id": str(category.id),
            "type": "EXPENSE",
            "amount": "50000.00",
            "currency_code": "KRW",
            "date": str(date.today()),
            "memo": "점심 식사",
            "is_fixed": False
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["amount"] == "50000.00"
    assert data["memo"] == "점심 식사"


@pytest.mark.asyncio
async def test_list_transactions(
    client: AsyncClient,
    auth_headers,
    test_categories,
    test_currencies
):
    """거래 목록 조회 테스트"""
    # 먼저 거래 생성
    category = test_categories[1]
    await client.post(
        "/api/transactions",
        json={
            "category_id": str(category.id),
            "type": "EXPENSE",
            "amount": "30000.00",
            "currency_code": "KRW",
            "date": str(date.today()),
            "is_fixed": False
        },
        headers=auth_headers
    )

    # 목록 조회
    response = await client.get("/api/transactions", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert len(data["items"]) >= 1


@pytest.mark.asyncio
async def test_get_transaction(
    client: AsyncClient,
    auth_headers,
    test_categories,
    test_currencies
):
    """거래 상세 조회 테스트"""
    category = test_categories[0]  # 급여 (INCOME)

    # 생성
    create_response = await client.post(
        "/api/transactions",
        json={
            "category_id": str(category.id),
            "type": "INCOME",
            "amount": "5000000.00",
            "currency_code": "KRW",
            "date": str(date.today()),
            "is_fixed": True
        },
        headers=auth_headers
    )
    transaction_id = create_response.json()["id"]

    # 조회
    response = await client.get(
        f"/api/transactions/{transaction_id}",
        headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["is_fixed"] == True


@pytest.mark.asyncio
async def test_delete_transaction(
    client: AsyncClient,
    auth_headers,
    test_categories,
    test_currencies
):
    """거래 삭제 테스트"""
    category = test_categories[1]

    # 생성
    create_response = await client.post(
        "/api/transactions",
        json={
            "category_id": str(category.id),
            "type": "EXPENSE",
            "amount": "10000.00",
            "currency_code": "KRW",
            "date": str(date.today()),
            "is_fixed": False
        },
        headers=auth_headers
    )
    transaction_id = create_response.json()["id"]

    # 삭제
    response = await client.delete(
        f"/api/transactions/{transaction_id}",
        headers=auth_headers
    )
    assert response.status_code == 204
