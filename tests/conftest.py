import asyncio
import os
from typing import AsyncGenerator
from decimal import Decimal

# 테스트용 환경변수 설정 (import 전에 설정해야 함)
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-testing-only")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
os.environ.setdefault("REFRESH_TOKEN_EXPIRE_DAYS", "7")

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.database import Base, get_db
from app.main import app
from app.models import User, Category, Currency
from app.models.category import CategoryType
from app.utils.security import hash_pin, create_access_token

# 테스트용 데이터베이스 URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
TestSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop():
    """이벤트 루프 픽스처"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """테스트용 DB 세션"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestSessionLocal() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """테스트용 HTTP 클라이언트"""
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    """테스트 사용자 생성"""
    user = User(pin_hash=hash_pin("1234"), default_currency="KRW")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def auth_headers(test_user: User) -> dict:
    """인증 헤더"""
    token = create_access_token(test_user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def test_currencies(db_session: AsyncSession) -> list[Currency]:
    """테스트 통화 생성"""
    currencies = [
        Currency(code="KRW", name="대한민국 원", symbol="₩", exchange_rate=Decimal("1.0")),
        Currency(code="USD", name="미국 달러", symbol="$", exchange_rate=Decimal("1350.0")),
    ]
    for c in currencies:
        db_session.add(c)
    await db_session.commit()
    return currencies


@pytest_asyncio.fixture
async def test_categories(db_session: AsyncSession) -> list[Category]:
    """테스트 카테고리 생성"""
    categories = [
        Category(name="급여", type=CategoryType.INCOME, is_system=True),
        Category(name="식비", type=CategoryType.EXPENSE, is_system=True),
    ]
    for c in categories:
        db_session.add(c)
    await db_session.commit()
    for c in categories:
        await db_session.refresh(c)
    return categories
