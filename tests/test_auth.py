import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register(client: AsyncClient):
    """사용자 등록 테스트"""
    response = await client.post(
        "/api/auth/register",
        json={"pin": "1234", "default_currency": "KRW"}
    )
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["default_currency"] == "KRW"


@pytest.mark.asyncio
async def test_login(client: AsyncClient, test_user):
    """로그인 테스트"""
    response = await client.post(
        "/api/auth/login",
        json={"user_id": str(test_user.id), "pin": "1234"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_pin(client: AsyncClient, test_user):
    """잘못된 PIN 로그인 테스트"""
    response = await client.post(
        "/api/auth/login",
        json={"user_id": str(test_user.id), "pin": "wrong"}
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user(client: AsyncClient, test_user, auth_headers):
    """현재 사용자 조회 테스트"""
    response = await client.get("/api/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_user.id)


@pytest.mark.asyncio
async def test_change_pin(client: AsyncClient, test_user, auth_headers):
    """PIN 변경 테스트"""
    response = await client.put(
        "/api/auth/pin",
        json={"old_pin": "1234", "new_pin": "5678"},
        headers=auth_headers
    )
    assert response.status_code == 200
