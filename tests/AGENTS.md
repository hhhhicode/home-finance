<!-- Generated: 2026-02-05 | Parent: ../AGENTS.md -->

# tests

## Purpose

Backend test suite for home-finance API using pytest and pytest-asyncio. Comprehensive testing coverage for authentication, transactions, assets, budgets, categories, and reports endpoints.

## Key Files

| File | Description |
|------|-------------|
| `conftest.py` | Pytest configuration and shared fixtures (database, client, users, currencies, categories) |
| `test_auth.py` | Authentication tests (register, login, PIN change, token refresh) |
| `test_transactions.py` | Transaction API tests (create, list, retrieve, delete, update) |
| `test_assets.py` | Asset API tests (create, list, summary, allocation) |
| `test_budgets.py` | Budget API tests (create, retrieve, list by month) |
| `test_categories.py` | Category API tests (list, create, manage system categories) |
| `test_reports.py` | Report API tests (monthly trend, category ratio, budget vs actual, asset forecast) |
| `__init__.py` | Package initialization |

## Testing Architecture

### Async Testing Framework

All tests use `pytest.mark.asyncio` for async/await support:

```python
@pytest.mark.asyncio
async def test_example(client: AsyncClient, auth_headers):
    response = await client.post("/api/endpoint", json={...}, headers=auth_headers)
    assert response.status_code == 201
```

### Test Database Setup

The test suite uses an in-memory SQLite database (`sqlite+aiosqlite:///./test.db`) to isolate test data:

1. **Session Scope** (`event_loop`): Single event loop for entire test session
2. **Function Scope** (`db_session`): Fresh database for each test function
3. **Cleanup**: Automatic table drop after each test

```python
# conftest.py
engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
TestSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

@pytest_asyncio.fixture(scope="function")
async def db_session():
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield session  # Test runs here

    # Drop tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
```

## Shared Fixtures (conftest.py)

### Core Fixtures

**`event_loop`**
- Scope: Session
- Provides: AsyncIO event loop for all async tests
- Pattern: Yields loop, closes after session

**`db_session`**
- Scope: Function (fresh DB per test)
- Provides: SQLAlchemy AsyncSession with isolated database
- Creates/drops tables automatically

**`client`**
- Scope: Function
- Provides: AsyncClient (httpx) connected to FastAPI test app
- Overrides `get_db` dependency with test session
- Cleans up dependency overrides after test

```python
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport) as ac:
        yield ac
    app.dependency_overrides.clear()
```

### Data Fixtures

**`test_user`**
- Creates: Single test user with PIN "1234"
- Default currency: KRW
- Returns: User object with id and pin_hash

**`auth_headers`**
- Depends on: `test_user`
- Creates: Valid JWT access token for test user
- Returns: Dict with Authorization header
- Pattern: `{"Authorization": "Bearer <token>"}`

**`test_currencies`**
- Creates: KRW (₩, rate=1.0) and USD ($, rate=1350.0)
- Returns: List of Currency objects
- Usage: Required for transaction, asset, and budget tests

**`test_categories`**
- Creates: Two system categories
  - "급여" (INCOME)
  - "식비" (EXPENSE)
- Returns: List of Category objects
- Usage: Required for transaction and budget tests

## Test Patterns & Best Practices

### 1. Authentication Tests

Test user registration, login, PIN management, and token operations:

```python
@pytest.mark.asyncio
async def test_login(client: AsyncClient, test_user):
    response = await client.post(
        "/api/auth/login",
        json={"user_id": str(test_user.id), "pin": "1234"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()
```

**Coverage:**
- ✅ User registration
- ✅ Login with valid PIN
- ✅ Login with invalid PIN (401)
- ✅ Current user retrieval
- ✅ PIN change

### 2. CRUD Operation Tests

Standard pattern for resource endpoints (transactions, assets, budgets):

```python
# CREATE
response = await client.post(
    "/api/transactions",
    json={...},
    headers=auth_headers
)
assert response.status_code == 201
id = response.json()["id"]

# READ (single)
response = await client.get(f"/api/transactions/{id}", headers=auth_headers)
assert response.status_code == 200

# READ (list with pagination)
response = await client.get("/api/transactions", headers=auth_headers)
assert "items" in response.json()
assert "total" in response.json()

# DELETE
response = await client.delete(f"/api/transactions/{id}", headers=auth_headers)
assert response.status_code == 204
```

### 3. API Response Validation

Always validate:
- HTTP status code (201 for create, 200 for read, 204 for delete)
- Response body structure (keys, data types)
- Decimal precision for amounts (string format)

```python
data = response.json()
assert data["amount"] == "50000.00"  # String format with 2 decimals
assert isinstance(data["id"], str)
assert "created_at" in data
```

### 4. Multi-Fixture Test Pattern

Combine multiple fixtures for complex scenarios:

```python
@pytest.mark.asyncio
async def test_budget_creation(
    client: AsyncClient,
    auth_headers,
    test_categories,
    test_currencies
):
    category = test_categories[1]
    response = await client.post(
        "/api/budgets",
        json={
            "category_id": str(category.id),
            "year_month": "2026-02",
            "amount": "500000.00",
            "currency_code": "KRW"
        },
        headers=auth_headers
    )
    assert response.status_code == 201
```

### 5. Date/Time Handling

Use `date.today()` for date parameters, `date.today() - timedelta()` for ranges:

```python
from datetime import date, timedelta

# Current date
"date": str(date.today())

# Date range (past 30 days)
today = date.today()
start = today - timedelta(days=30)
params = {"start_date": str(start), "end_date": str(today)}
```

## Test Execution

### Run All Tests

```bash
# Run all tests with pytest discovery
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth.py

# Run specific test function
pytest tests/test_auth.py::test_login
```

### Code Coverage

```bash
# Generate coverage report
pytest --cov=app --cov-report=html

# Show coverage in terminal
pytest --cov=app --cov-report=term-missing
```

### Debug & Development

```bash
# Run with print output (no capture)
pytest -s

# Run with traceback on first failure
pytest -x

# Run with detailed info
pytest -vv --tb=long
```

### Continuous Integration

Tests run automatically on GitHub Actions:
```bash
# In CI/CD pipeline
pytest --cov=app
```

## Dependencies on app/ Modules

### Database Models

Tests import and use these models from `app/models/`:

| Model | Used In |
|-------|---------|
| `User` | test_auth.py (user creation, authentication) |
| `Transaction` | test_transactions.py (CRUD operations) |
| `Asset` | test_assets.py (asset management) |
| `Budget` | test_budgets.py (budget planning) |
| `Category` | test_categories.py, most tests (categorization) |
| `Currency` | All tests (multi-currency support) |

```python
from app.models import User, Transaction, Asset, Budget, Category, Currency
```

### Services

Tests call service layer through API endpoints. Direct service imports optional:

```python
from app.services.auth_service import AuthService
from app.services.transaction_service import TransactionService
from app.services.asset_service import AssetService
from app.services.budget_service import BudgetService
from app.services.report_service import ReportService
```

### Utils

Security utilities for user setup:

```python
from app.utils.security import hash_pin, create_access_token
```

### Configuration

Database and app settings:

```python
from app.database import Base, get_db
from app.main import app
from app.config import settings
```

## Environment Setup

### Test Environment Variables

Set in `conftest.py` before app import:

```python
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-testing-only")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
os.environ.setdefault("REFRESH_TOKEN_EXPIRE_DAYS", "7")
```

### Database Isolation

- **Test DB**: In-memory SQLite (`./test.db`)
- **Production DB**: PostgreSQL (see `DATABASE_URL` in `.env`)
- **Isolation**: Each test function gets fresh database state

## For AI Agents

### Writing New Tests

**Step 1: Plan test cases**
- Identify endpoint to test
- List happy path and error cases
- Determine required fixtures

**Step 2: Create test function**

```python
@pytest.mark.asyncio
async def test_feature_name(client: AsyncClient, auth_headers, needed_fixtures):
    # Setup data if needed

    # Execute request
    response = await client.post(
        "/api/endpoint",
        json={...},
        headers=auth_headers
    )

    # Assert response
    assert response.status_code == 201
    data = response.json()
    assert data["field"] == "expected_value"
```

**Step 3: Follow patterns**
- Use appropriate fixture combination
- Name test clearly: `test_<endpoint>_<scenario>`
- Test both success and failure cases
- Validate response structure, not just status code

### Adding New Fixtures

Add to `conftest.py` with appropriate scope:

```python
@pytest_asyncio.fixture
async def my_test_data(db_session: AsyncSession) -> MyModel:
    """Description of what this fixture creates"""
    instance = MyModel(...)
    db_session.add(instance)
    await db_session.commit()
    await db_session.refresh(instance)
    return instance
```

### Testing Patterns by Feature

**Auth**: Test login flow, token validation, PIN change
**CRUD**: Test create, read, list, update, delete operations
**Validation**: Test invalid input handling (400 errors)
**Authorization**: Test access control (403 errors)
**Business Logic**: Test calculations, budgets, forecasts

### Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| `RuntimeError: Event loop is closed` | Use `event_loop` fixture with session scope |
| `AsyncSession not in transaction` | Ensure `db_session` fixture is properly yielded |
| `dependency_overrides not clearing` | Cleanup happens in `client` fixture teardown |
| `Decimal precision errors` | Always use string format: `"50000.00"` not `50000.0` |
| `UUID serialization errors` | Convert to string: `str(user.id)` |

## Quick Start Commands

```bash
# Install dependencies
pip install -r requirements.txt
pip install pytest pytest-asyncio pytest-cov httpx

# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_auth.py -v

# Run in watch mode (requires pytest-watch)
ptw -- -v
```

## Test Coverage Goals

| Module | Target Coverage |
|--------|-----------------|
| API (routes) | 80%+ |
| Services | 90%+ |
| Models | 70%+ |
| Utils | 95%+ |
| **Overall** | **85%+** |

<!-- MANUAL: Any manually added notes below this line are preserved on regeneration -->
