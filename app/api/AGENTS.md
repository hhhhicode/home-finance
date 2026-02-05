<!-- Parent: ../AGENTS.md -->

# FastAPI API Routers

## Purpose

FastAPI APIRouter handlers exposing the REST API for the home-finance application. This layer handles HTTP request/response serialization, parameter validation, dependency injection, and delegates business logic to the service layer. Each router manages a distinct domain (auth, transactions, assets, budgets, categories, currencies, reports).

**Key Characteristics:**
- Each file exports a single `APIRouter` instance with a consistent prefix (`/api/{domain}`)
- All endpoints are `async` and use FastAPI dependency injection
- Authentication enforced via `get_current_user_id` dependency on protected endpoints
- Database session injected via `get_db` dependency
- Request/response schemas validated with Pydantic
- Business logic delegated to service layer classes

---

## Directory Structure

```
api/
├── __init__.py           # Router aggregation - combines all routers
├── auth.py               # Authentication endpoints (register, login, refresh, PIN)
├── transactions.py       # Transaction CRUD with filtering and pagination
├── assets.py             # Asset management (bank accounts, investments)
├── budgets.py            # Budget planning and management
├── categories.py         # Transaction category management
├── currencies.py         # Currency reference data and exchange rates
├── reports.py            # Financial reporting and forecasting
└── AGENTS.md             # This file
```

---

## Key Files Reference

| File | Prefix | Methods | Tags | Purpose |
|------|--------|---------|------|---------|
| **auth.py** | `/api/auth` | POST, PUT, GET | Authentication | User registration, PIN-based login, token refresh, current user info |
| **transactions.py** | `/api/transactions` | GET, POST, PUT, DELETE | Transactions | Income/expense transaction CRUD with filtering, pagination, fixed transaction support |
| **assets.py** | `/api/assets` | GET, POST, PUT, DELETE | Assets | Bank accounts and investment asset management with summary view |
| **budgets.py** | `/api/budgets` | GET, POST, PUT, DELETE | Budgets | Monthly budget planning and management by category |
| **categories.py** | `/api/categories` | GET, POST, PUT, DELETE | Categories | Custom transaction category management (income/expense types) |
| **currencies.py** | `/api/currencies` | GET, PUT | Currencies | Supported currency list and manual exchange rate updates |
| **reports.py** | `/api/reports` | GET | Reports | Financial analysis: monthly trends, category ratios, budget vs actual, asset forecasts |

---

## Router Patterns & Architecture

### 1. Router Initialization Pattern

All routers follow this standard pattern:

```python
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.domain_service import DomainService
from app.utils.security import get_current_user_id

router = APIRouter(prefix="/api/domain", tags=["DomainName"])
```

**Components:**
- `prefix`: All endpoints under this router use this path prefix
- `tags`: Organize endpoints in API documentation (Swagger/ReDoc)

### 2. Dependency Injection Pattern

FastAPI injects dependencies into endpoint function signatures:

```python
async def endpoint(
    # Path parameter (required)
    item_id: UUID,

    # Query parameter with validation
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),

    # Injected user ID from JWT token
    user_id: UUID = Depends(get_current_user_id),

    # Injected async database session
    db: AsyncSession = Depends(get_db)
):
    service = DomainService(db)
    return await service.method(user_id, ...)
```

**Dependency Flow:**
1. `get_current_user_id`: Extracts and validates JWT token from Authorization header
2. `get_db`: Provides SQLAlchemy async session (cleaned up after response)
3. Services instantiated with the injected session

### 3. Authentication Guard Pattern

Protected endpoints use `get_current_user_id` dependency:

```python
# Public endpoint (no auth required)
@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(data: UserRegister, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    return await service.register(data)

# Protected endpoint (requires valid JWT)
@router.get("/me", response_model=UserResponse)
async def get_current_user(
    user_id: UUID = Depends(get_current_user_id),  # Enforces authentication
    db: AsyncSession = Depends(get_db)
):
    service = AuthService(db)
    return await service.get_user(user_id)
```

**Security:**
- Auth header: `Authorization: Bearer {access_token}`
- Invalid/missing token: `HTTPException(status_code=401)`
- All resource endpoints filter results by `user_id` for data isolation

### 4. Service Instantiation Pattern

Services are instantiated per-request with the injected session:

```python
# Service uses injected session for ALL database operations
service = TransactionService(db)
transactions, total = await service.list(user_id, filters, skip, limit)
```

**Why per-request:** Ensures clean transaction isolation and proper session cleanup.

### 5. Response Model Pattern

All endpoints specify `response_model` for automatic serialization and validation:

```python
@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    data: TransactionCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    # Response automatically serialized to TransactionResponse schema
    service = TransactionService(db)
    return await service.create(user_id, data)
```

---

## Common Patterns by Endpoint Type

### CRUD Endpoints

**List (Read Many with Pagination):**
```python
@router.get("", response_model=dict)  # dict with items, total, skip, limit
async def list_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    service = ItemService(db)
    items, total = await service.list(user_id, skip, limit)
    return {
        "items": [ItemResponse.model_validate(item) for item in items],
        "total": total,
        "skip": skip,
        "limit": limit
    }
```

**Get (Read Single):**
```python
@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(
    item_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    service = ItemService(db)
    return await service.get(user_id, item_id)
```

**Create:**
```python
@router.post("", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(
    data: ItemCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    service = ItemService(db)
    return await service.create(user_id, data)
```

**Update:**
```python
@router.put("/{item_id}", response_model=ItemResponse)
async def update_item(
    item_id: UUID,
    data: ItemUpdate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    service = ItemService(db)
    return await service.update(user_id, item_id, data)
```

**Delete:**
```python
@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    service = ItemService(db)
    await service.delete(user_id, item_id)
    # No response body for 204 No Content
```

### Filtering & Pagination Pattern

Complex list endpoints support optional filters and pagination:

```python
@router.get("", response_model=dict)
async def list_items(
    # Filters (all optional)
    type: Optional[CategoryType] = None,
    category_id: Optional[UUID] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,

    # Pagination
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),

    # Auth & DB
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    # Pass filters to service
    filters = ItemFilter(
        type=type,
        category_id=category_id,
        start_date=start_date,
        end_date=end_date
    )

    service = ItemService(db)
    items, total = await service.list(user_id, filters, skip, limit)

    return {
        "items": [ItemResponse.model_validate(item) for item in items],
        "total": total,
        "skip": skip,
        "limit": limit
    }
```

### Query Parameter Validation Pattern

FastAPI's `Query` provides validation and documentation:

```python
@router.get("/search")
async def search(
    q: str = Query(..., min_length=1, max_length=100),           # Required, length limits
    year_month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),      # Regex pattern
    months: int = Query(12, ge=1, le=24),                         # Min/max values
    currency: str = Query("KRW", max_length=3),                   # Default value
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    pass
```

---

## Individual Router Documentation

### auth.py

**Purpose:** User authentication and account management

**Endpoints:**

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| POST | `/api/auth/register` | No | Create new user with PIN |
| POST | `/api/auth/login` | No | Authenticate with user_id + PIN, get JWT tokens |
| POST | `/api/auth/refresh` | No | Refresh expired access token using refresh token |
| PUT | `/api/auth/pin` | Yes | Change user's PIN (requires old PIN) |
| GET | `/api/auth/me` | Yes | Get current user information |

**Key Patterns:**
- No user_id in register/login (creates or finds user)
- PIN-based authentication (not password)
- Token types: `access` (short-lived) vs `refresh` (long-lived)
- User isolation: Only current user can change their PIN

---

### transactions.py

**Purpose:** Income and expense transaction CRUD operations

**Endpoints:**

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| GET | `/api/transactions` | Yes | List transactions with filtering and pagination |
| GET | `/api/transactions/fixed` | Yes | List recurring/fixed transactions |
| GET | `/api/transactions/{id}` | Yes | Get transaction details |
| POST | `/api/transactions` | Yes | Create new transaction |
| PUT | `/api/transactions/{id}` | Yes | Update transaction |
| DELETE | `/api/transactions/{id}` | Yes | Delete transaction |

**Filters:**
- `type`: INCOME or EXPENSE (CategoryType enum)
- `category_id`: Filter by category UUID
- `start_date`, `end_date`: Date range filtering
- `is_fixed`: Show only fixed/recurring transactions
- `currency_code`: Filter by currency

**Pagination:** `skip` (0-based offset), `limit` (1-100, default 50)

**Key Patterns:**
- List returns paginated response with total count
- Fixed transactions are a subset (recurring monthly)
- Multi-currency support
- Date range filtering for reports

---

### assets.py

**Purpose:** Asset management (bank accounts, investments)

**Endpoints:**

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| GET | `/api/assets` | Yes | List all user assets |
| GET | `/api/assets/summary` | Yes | Get total asset value in base currency |
| GET | `/api/assets/{id}` | Yes | Get asset details |
| POST | `/api/assets` | Yes | Create new asset |
| PUT | `/api/assets/{id}` | Yes | Update asset |
| DELETE | `/api/assets/{id}` | Yes | Delete asset |

**Query Parameters:**
- `/summary?base_currency=KRW`: Convert all assets to base currency

**Key Patterns:**
- Summary endpoint aggregates all assets with currency conversion
- No filtering on list endpoint (assumes low volume)

---

### budgets.py

**Purpose:** Monthly budget planning and management

**Endpoints:**

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| GET | `/api/budgets` | Yes | List budgets (optionally filtered by month) |
| GET | `/api/budgets/{year_month}` | Yes | Get budgets for specific month (YYYY-MM format) |
| POST | `/api/budgets` | Yes | Create budget for category and month |
| PUT | `/api/budgets/{id}` | Yes | Update budget amount |
| DELETE | `/api/budgets/{id}` | Yes | Delete budget |

**Query Parameters:**
- `year_month`: Filter by month (YYYY-MM format, regex validated)

**Key Patterns:**
- Year-month format: `2025-12`
- Budget tied to category and time period
- Used by reports for budget vs actual comparison

---

### categories.py

**Purpose:** Transaction category management

**Endpoints:**

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| GET | `/api/categories` | Yes | List categories (optionally by type) |
| POST | `/api/categories` | Yes | Create custom category |
| PUT | `/api/categories/{id}` | Yes | Update category |
| DELETE | `/api/categories/{id}` | Yes | Delete category |

**Query Parameters:**
- `type`: Filter by INCOME or EXPENSE (CategoryType enum)

**Key Patterns:**
- Categories have types (INCOME vs EXPENSE)
- User can create custom categories
- Categories used by transactions and budgets

---

### currencies.py

**Purpose:** Currency reference data and exchange rates

**Endpoints:**

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| GET | `/api/currencies` | No | List all supported currencies with rates |
| PUT | `/api/currencies/{code}/rate` | No | Update exchange rate for currency |

**Key Patterns:**
- No authentication required (reference data)
- Supports manual exchange rate updates
- Currency code: 3-char ISO codes (KRW, USD, JPY, etc.)

---

### reports.py

**Purpose:** Financial reporting, analysis, and forecasting

**Endpoints:**

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| GET | `/api/reports/monthly-trend` | Yes | Income/expense trend over N months |
| GET | `/api/reports/category-ratio` | Yes | Breakdown of spending by category |
| GET | `/api/reports/budget-vs-actual` | Yes | Budget vs actual spending for month |
| GET | `/api/reports/asset-forecast` | Yes | Projected asset value N months ahead |

**Query Parameters (all):**
- `base_currency`: Convert to currency (default KRW)

**Query Parameters (monthly-trend):**
- `months`: 1-24 months of history (default 12)

**Query Parameters (category-ratio):**
- `start_date`: Required, ISO date format
- `end_date`: Required, ISO date format

**Query Parameters (budget-vs-actual):**
- `year_month`: Required, YYYY-MM format

**Query Parameters (asset-forecast):**
- `months`: 1-60 months ahead (default 12)

**Key Patterns:**
- All reports support base currency conversion
- Monthly trend shows income AND expense
- Category ratio focuses on expenses
- Budget vs actual compares planned vs actual spending
- Asset forecast uses historical data to project future values

---

## Router Aggregation (__init__.py)

The `__init__.py` file aggregates all routers into a single `api_router`:

```python
from fastapi import APIRouter
from app.api import auth, transactions, assets, budgets, categories, currencies, reports

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(transactions.router)
api_router.include_router(assets.router)
api_router.include_router(budgets.router)
api_router.include_router(categories.router)
api_router.include_router(currencies.router)
api_router.include_router(reports.router)
```

**Usage in app/main.py:**
```python
from app.api import api_router

app = FastAPI()
app.include_router(api_router)  # All routers available at /api/*
```

**Result:** All routes accessible under `/api/` prefix with their domain-specific sub-prefixes.

---

## Data Flow Example: Creating a Transaction

```
1. Client POST /api/transactions
   {
     "amount": 50000,
     "type": "EXPENSE",
     "category_id": "uuid-...",
     "currency_code": "KRW"
   }

2. FastAPI validates request against TransactionCreate schema

3. Dependency injection:
   - Extracts JWT token → decodes → UUID user_id
   - Gets async database session → AsyncSession db

4. Handler calls:
   service = TransactionService(db)
   return await service.create(user_id, data)

5. Service:
   - Creates Transaction model instance
   - Adds to session, commits
   - Refreshes for DB-generated values (id, timestamps)

6. Handler converts model → TransactionResponse schema

7. FastAPI serializes response as JSON with 201 status
   {
     "id": "uuid-...",
     "user_id": "uuid-...",
     "amount": 50000,
     "type": "EXPENSE",
     "category_id": "uuid-...",
     "currency_code": "KRW",
     "created_at": "2025-12-15T10:30:00Z"
   }
```

---

## Common Development Patterns

### Adding a New Endpoint

1. **Define request/response schemas** in `app/schemas/domain.py`
2. **Add service method** in `app/services/domain_service.py`
3. **Add API endpoint** in `app/api/domain.py`

Example:
```python
# 1. Schema (schemas/transaction.py)
class TransactionCreate(BaseModel):
    amount: Decimal
    type: CategoryType
    category_id: UUID
    currency_code: str

# 2. Service method (services/transaction_service.py)
async def create(self, user_id: UUID, data: TransactionCreate) -> Transaction:
    obj = Transaction(user_id=user_id, **data.dict())
    self.db.add(obj)
    await self.db.commit()
    await self.db.refresh(obj)
    return obj

# 3. API endpoint (api/transactions.py)
@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    data: TransactionCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    service = TransactionService(db)
    return await service.create(user_id, data)
```

### Adding a Query Filter

1. **Add field to filter schema** (e.g., `TransactionFilter`)
2. **Extend list endpoint** with query parameter
3. **Service applies filter** in query

Example:
```python
# 1. Filter schema (schemas/transaction.py)
class TransactionFilter(BaseModel):
    type: Optional[CategoryType] = None
    category_id: Optional[UUID] = None

# 2. Endpoint (api/transactions.py)
@router.get("", response_model=dict)
async def list_transactions(
    type: Optional[CategoryType] = None,
    category_id: Optional[UUID] = None,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    filters = TransactionFilter(type=type, category_id=category_id)
    service = TransactionService(db)
    items, total = await service.list(user_id, filters, skip, limit)

# 3. Service applies filter
async def list(self, user_id: UUID, filters: TransactionFilter, skip: int, limit: int):
    query = select(Transaction).where(Transaction.user_id == user_id)
    if filters.type:
        query = query.where(Transaction.type == filters.type)
    if filters.category_id:
        query = query.where(Transaction.category_id == filters.category_id)
    # Execute and return
```

---

## Error Handling

All errors raised in services should be `HTTPException`:

```python
from fastapi import HTTPException, status

# In service
if not user:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="User not found"
    )

# In endpoint (just let it propagate)
@router.get("/{user_id}")
async def get_user(user_id: UUID, db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    return await service.get(user_id)  # HTTPException auto-converted to 404 response
```

---

## Testing Endpoints

### Unit Test (Service)

```python
import pytest
from app.services.transaction_service import TransactionService

@pytest.mark.asyncio
async def test_create_transaction(test_db, user_id):
    service = TransactionService(test_db)
    data = TransactionCreate(
        amount=50000,
        type=CategoryType.EXPENSE,
        category_id=uuid.uuid4(),
        currency_code="KRW"
    )
    transaction = await service.create(user_id, data)
    assert transaction.id is not None
    assert transaction.amount == 50000
```

### Integration Test (Endpoint)

```python
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_create_transaction_endpoint(client, auth_headers):
    response = await client.post(
        "/api/transactions",
        headers=auth_headers,
        json={
            "amount": 50000,
            "type": "EXPENSE",
            "category_id": "uuid-...",
            "currency_code": "KRW"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["amount"] == 50000
```

---

## Common Gotchas

1. **Always use `response_model`** for automatic serialization and validation
   - Prevents accidental data exposure
   - Documents API response shape

2. **Pagination bounds:** `limit` defaults to 50, max 100 to prevent resource exhaustion

3. **Query parameter regex:** Year-month format enforced with `pattern=r"^\d{4}-\d{2}$"`

4. **Status codes matter:**
   - `201 Created` for POST (create)
   - `204 No Content` for DELETE (no response body)
   - `200 OK` for GET/PUT (default)

5. **No response body for 204:** Don't return anything for DELETE endpoints

6. **User isolation:** Always inject `user_id` via dependency for ALL protected endpoints

7. **Optional filters:** Use `Optional[Type] = None` for optional query parameters

8. **Currency code validation:** Limited to 3 characters by `max_length=3` in Query

---

## API Documentation

FastAPI automatically generates interactive API docs at:
- **Swagger UI:** `/docs`
- **ReDoc:** `/redoc`

**Documentation derived from:**
- Docstrings (endpoint descriptions)
- Type hints (parameter types)
- `response_model` (response schema)
- `Query(description="...")` (parameter details)
- Tags (endpoint grouping)

Example with full documentation:
```python
@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: UUID = Path(..., description="Transaction UUID"),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a single transaction by ID.

    - **transaction_id**: UUID of the transaction to retrieve
    - Returns: TransactionResponse with all transaction details
    """
    service = TransactionService(db)
    return await service.get(user_id, transaction_id)
```

---

## AI Agent Working Instructions

### Before Making Changes to Routes

1. **Read the target router file** (e.g., transactions.py)
2. **Review related schemas** in `app/schemas/`
3. **Check service implementation** in `app/services/`
4. **Verify authentication requirements** - are user_id/db dependencies present?
5. **Check for user isolation** - all queries filter by `user_id`

### When Adding New Routes

1. **Define request/response schemas first** (schemas/domain.py)
2. **Implement service methods** (services/domain_service.py)
3. **Add API routes** (api/domain.py) following existing patterns
4. **Add status code** (`status.HTTP_201_CREATED` for POST, etc.)
5. **Inject required dependencies** (user_id, db)
6. **Specify response_model** for automatic validation
7. **Add docstring** (Korean comments are OK)
8. **Write tests** (unit + integration)

### When Debugging Route Issues

1. **Check FastAPI dependency injection** - are Depends() correct?
2. **Verify schema validation** - Pydantic errors are explicit
3. **Check service layer** - most bugs are in query logic
4. **Validate JWT token** - run with `Authorization: Bearer {token}`
5. **Test with curl/Postman** before blaming the code

### Code Quality Checklist

- [ ] All endpoints are `async def`
- [ ] All endpoints have `response_model`
- [ ] Protected endpoints have `user_id = Depends(get_current_user_id)` dependency
- [ ] All endpoints have `db: AsyncSession = Depends(get_db)`
- [ ] Status codes are explicit (`status.HTTP_201_CREATED`, etc.)
- [ ] Query parameters use `Query()` with validation
- [ ] Docstrings explain what endpoint does
- [ ] Services are instantiated in endpoint
- [ ] Service methods called with `await`
- [ ] User isolation enforced (queries filter by user_id)
- [ ] Tests cover both success and error cases

---

## Related Documentation

- **Parent:** [../AGENTS.md](../AGENTS.md) - App-level architecture
- **Schemas:** [../schemas/AGENTS.md](../schemas/AGENTS.md) - Request/response validation
- **Services:** [../services/AGENTS.md](../services/AGENTS.md) - Business logic layer
- **Database:** [../database.py](../database.py) - Session management
- **Security:** [../utils/security.py](../utils/security.py) - JWT and authentication

---

**Last Updated:** 2026-02-05
**Maintained By:** Development Team
**Python Version:** 3.10+
**Framework Version:** FastAPI 0.104+
