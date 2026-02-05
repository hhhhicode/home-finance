<!-- Parent: ../AGENTS.md -->

# Home Finance - FastAPI Backend Application

## Purpose

FastAPI backend application providing RESTful APIs for personal/household finance management. Implements layered architecture with clear separation of concerns: API routers → business logic (services) → database models.

**Key Characteristics:**
- Async-first architecture using SQLAlchemy async ORM
- JWT-based authentication with PIN-based login
- Multi-tenant user isolation
- Support for multiple currencies and transaction types
- Financial reporting and forecasting capabilities

---

## Directory Structure

```
app/
├── api/                 # FastAPI route handlers
├── models/              # SQLAlchemy ORM models
├── schemas/             # Pydantic validation schemas
├── services/            # Business logic layer
├── utils/               # Utility functions
├── config.py            # Configuration management
├── database.py          # Database connection & session
├── main.py              # FastAPI application factory
└── __init__.py
```

---

## Key Files Reference

| File | Purpose | Key Exports |
|------|---------|-------------|
| **main.py** | FastAPI app initialization, middleware setup, health check | `app: FastAPI` |
| **config.py** | Environment-based settings management | `settings: Settings` |
| **database.py** | Async SQLAlchemy engine, session factory, dependency | `engine`, `AsyncSessionLocal`, `Base`, `get_db()` |
| **__init__.py** | Package initialization (empty) | - |

---

## Subdirectories

| Directory | Purpose | Documentation |
|-----------|---------|---|
| **api/** | FastAPI APIRouter handlers for each domain (auth, transactions, assets, budgets, categories, currencies, reports) | [api/AGENTS.md](./api/AGENTS.md) |
| **models/** | SQLAlchemy declarative models defining database schema (User, Transaction, Asset, Budget, Category, Currency) | [models/AGENTS.md](./models/AGENTS.md) |
| **schemas/** | Pydantic BaseModel schemas for request/response validation | [schemas/AGENTS.md](./schemas/AGENTS.md) |
| **services/** | Business logic services implementing CRUD and domain operations | [services/AGENTS.md](./services/AGENTS.md) |
| **utils/** | Utility modules: security (JWT, PIN hashing), currency conversion | [utils/AGENTS.md](./utils/AGENTS.md) |

---

## Architecture Patterns

### Layered Architecture

```
API Layer (api/)
    ↓ (depends on)
Service Layer (services/)
    ↓ (depends on)
Data Access Layer (models/)
    ↓ (depends on)
Database (PostgreSQL async)
```

Each layer has a single responsibility and communicates through well-defined interfaces.

### Dependency Injection (FastAPI style)

```python
# In API routes, dependencies are injected:
async def endpoint(
    user_id: UUID = Depends(get_current_user_id),  # From security.py
    db: AsyncSession = Depends(get_db)              # From database.py
):
    service = AuthService(db)  # Instantiate service with injected session
    return await service.get_user(user_id)
```

**Key Principle:** Services receive `AsyncSession` from the dependency injection container, never instantiate their own connections.

### Async/Await Throughout

All database operations are `async` using SQLAlchemy's async engine:

```python
# Database queries always await
result = await self.db.execute(select(User).where(User.id == user_id))
user = result.scalar_one_or_none()

# Session operations always await
await self.db.commit()
await self.db.refresh(user)
```

**Why:** Enables efficient concurrent request handling without blocking threads.

### Service Layer Pattern

Each domain has a dedicated service class handling all business logic:

```python
class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, data: UserRegister) -> User:
        """Create new user with hashed PIN"""
        # Business logic here
```

**Responsibilities:**
- Query building and data fetching
- Validation and error handling
- Transactions and commits
- Business rule enforcement

---

## Common Development Patterns

### Creating a New Endpoint

1. **Define schema** (schemas/domain.py):
   ```python
   class DomainCreate(BaseModel):
       field1: str
       field2: int
   ```

2. **Create/update service method** (services/domain_service.py):
   ```python
   async def create(self, user_id: UUID, data: DomainCreate) -> Domain:
       obj = Domain(user_id=user_id, **data.dict())
       self.db.add(obj)
       await self.db.commit()
       await self.db.refresh(obj)
       return obj
   ```

3. **Add API route** (api/domain.py):
   ```python
   @router.post("/items", response_model=DomainResponse)
   async def create_item(
       data: DomainCreate,
       user_id: UUID = Depends(get_current_user_id),
       db: AsyncSession = Depends(get_db)
   ):
       service = DomainService(db)
       return await service.create(user_id, data)
   ```

### Database Query Pattern

Always use SQLAlchemy's select API:

```python
from sqlalchemy import select, and_

# Single item by condition
result = await self.db.execute(
    select(Model).where(and_(Model.id == id, Model.user_id == user_id))
)
item = result.scalar_one_or_none()

# List with filtering
query = select(Model).where(Model.user_id == user_id)
if filters.category_id:
    query = query.where(Model.category_id == filters.category_id)
result = await self.db.execute(query)
items = list(result.scalars().all())
```

### Error Handling

Raise `HTTPException` from services, let FastAPI convert to responses:

```python
from fastapi import HTTPException, status

if not user:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="User not found"
    )
```

### Authentication Pattern

Use `get_current_user_id` dependency from security.py:

```python
async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> uuid.UUID:
    payload = decode_token(credentials.credentials)
    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token type")
    return uuid.UUID(payload["sub"])
```

Then inject in routes:

```python
async def protected_endpoint(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    # user_id is automatically extracted and validated from JWT
```

---

## Core Dependencies

### Internal Dependencies

| Module | Used By | Purpose |
|--------|---------|---------|
| **config.py** | database.py, utils/security.py | Provides `Settings` singleton with env vars |
| **database.py** | All services, all API routes | Provides `get_db()` dependency for async sessions |
| **utils/security.py** | auth_service.py, API routes | JWT tokens, PIN hashing, auth dependency |
| **utils/currency.py** | report_service.py, transaction_service.py | Currency conversion utilities |

### External Dependencies

| Package | Version | Usage |
|---------|---------|-------|
| **fastapi** | Latest | Web framework, routing, dependency injection |
| **sqlalchemy** | >=2.0 | ORM, async query building, models |
| **pydantic** | >=2.0 | Request/response validation, settings |
| **pydantic-settings** | Latest | Environment variable management |
| **python-jose** | Latest | JWT encoding/decoding |
| **passlib** | Latest | Password/PIN hashing (bcrypt) |
| **python-multipart** | Latest | Form data parsing |
| **psycopg** | >=3.0 | PostgreSQL async driver |

---

## Testing Requirements

### Test Structure

```
tests/
├── unit/
│   ├── test_auth_service.py
│   ├── test_transaction_service.py
│   └── ...
├── integration/
│   ├── test_auth_endpoints.py
│   ├── test_transaction_endpoints.py
│   └── ...
└── fixtures/
    ├── conftest.py
    └── db_fixtures.py
```

### Testing Tools

- **pytest**: Test runner
- **pytest-asyncio**: Async test support
- **httpx**: Async HTTP client for endpoint testing
- **pytest-cov**: Coverage reporting

### Test Database

Use SQLite in-memory database for tests:

```python
# conftest.py
@pytest.fixture
async def test_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = async_sessionmaker(engine, class_=AsyncSession)
    yield async_session

    await engine.dispose()
```

### Test Examples

**Service unit test:**
```python
async def test_auth_service_register(test_db):
    service = AuthService(test_db)
    user = await service.register(UserRegister(pin="1234"))
    assert user.id is not None
    assert user.default_currency == "KRW"
```

**Endpoint integration test:**
```python
async def test_register_endpoint(client):
    response = await client.post("/api/auth/register", json={
        "pin": "1234",
        "default_currency": "KRW"
    })
    assert response.status_code == 201
    assert "id" in response.json()
```

---

## Configuration Management

### Environment Variables (config.py)

```python
class Settings(BaseSettings):
    database_url: str                        # PostgreSQL connection string
    secret_key: str                          # JWT signing key
    access_token_expire_minutes: int = 30   # JWT expiration
    refresh_token_expire_days: int = 7      # Refresh token expiration

    class Config:
        env_file = ".env"
```

### Example .env

```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost/home_finance
SECRET_KEY=your-secret-key-here-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
CORS_ORIGINS=http://localhost:3000,https://example.com
```

### Loading Configuration

```python
from app.config import settings

# Use anywhere
database_url = settings.database_url
```

---

## Common Gotchas

1. **Always await database operations**: `await self.db.commit()`, not `self.db.commit()`

2. **Use `scalar_one_or_none()` for single items**: Returns `None` if not found (safe), raises if multiple rows

3. **Refresh after commit**: `await self.db.refresh(obj)` to get database-generated values (timestamps, defaults)

4. **User isolation**: Always filter by `user_id` in queries to prevent data leaks

5. **Token types matter**: Access tokens have `type: "access"`, refresh tokens have `type: "refresh"`

6. **Exclude unset fields in updates**: `data.model_dump(exclude_unset=True)` to allow partial updates

7. **Use relationships carefully**: Lazy loading in async context requires explicit loading

---

## AI Agent Working Instructions

### Before Making Changes

1. **Read the target file and 2-3 similar files** to understand patterns
2. **Check config.py** for environment-based settings
3. **Verify user isolation** - all queries must filter by `user_id`
4. **Review security.py** for authentication patterns

### When Adding Features

1. **Add schema first** (schemas/domain.py) - define request/response shape
2. **Add service methods** (services/domain_service.py) - implement business logic
3. **Add API endpoints** (api/domain.py) - expose functionality
4. **Add tests** (tests/) - verify behavior
5. **Update this file** if architecture patterns change

### When Debugging

1. **Check database.py** first - async session issues are common
2. **Verify JWT encoding/decoding** in security.py
3. **Check schema validation** - Pydantic errors are explicit
4. **Look at service layer** - most bugs are in query logic
5. **Test with curl/Postman** before blaming the code

### Code Quality Checklist

- [ ] All database operations are `async/await`
- [ ] All services receive `db: AsyncSession` in `__init__`
- [ ] All endpoints are `async def`
- [ ] All queries filter by `user_id` for data isolation
- [ ] Schemas use Pydantic validation (Field, validators)
- [ ] Services raise `HTTPException` for errors
- [ ] No hardcoded strings - use `status.HTTP_*` constants
- [ ] Tests mock database operations with test fixtures
- [ ] Type hints are complete (no `any`)

---

## Running the Application

### Development Server

```bash
# Install dependencies
pip install -r requirements.txt

# Start server with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=app tests/

# Specific test file
pytest tests/unit/test_auth_service.py -v

# Watch mode (requires pytest-watch)
ptw
```

### Database Migrations

Uses Alembic for schema migrations:

```bash
# Create migration
alembic revision --autogenerate -m "Add new column"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## API Routes Summary

| Router | Prefix | Methods | Purpose |
|--------|--------|---------|---------|
| auth.py | /api/auth | POST /register, /login, /refresh | Authentication (PIN-based) |
| transactions.py | /api/transactions | CRUD operations | Income/expense transactions |
| assets.py | /api/assets | CRUD operations | Bank accounts, investments |
| budgets.py | /api/budgets | CRUD operations | Budget planning |
| categories.py | /api/categories | CRUD operations | Transaction categories |
| currencies.py | /api/currencies | GET | Currency reference data |
| reports.py | /api/reports | GET | Financial reports, analysis |

See subdirectory AGENTS.md files for detailed endpoint documentation.

---

## Related Documentation

- **Parent:** [../AGENTS.md](../AGENTS.md) - Project root documentation
- **API Layer:** [api/AGENTS.md](./api/AGENTS.md)
- **Models:** [models/AGENTS.md](./models/AGENTS.md)
- **Schemas:** [schemas/AGENTS.md](./schemas/AGENTS.md)
- **Services:** [services/AGENTS.md](./services/AGENTS.md)
- **Utils:** [utils/AGENTS.md](./utils/AGENTS.md)

---

**Last Updated:** 2026-02-05
**Maintained By:** Development Team
**Python Version:** 3.10+
**Framework Version:** FastAPI 0.104+
