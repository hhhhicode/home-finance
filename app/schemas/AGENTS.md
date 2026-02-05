<!-- Parent: ../AGENTS.md -->

# Schemas Directory

**Purpose:** Pydantic v2 schema definitions for request/response validation and serialization across the application.

## Overview

This directory contains all data validation schemas used throughout the home-finance application. Each schema module defines:
- **Create/Update schemas** - Input validation for API requests
- **Response schemas** - Output serialization for API responses
- **Filter schemas** - Query parameter validation for list operations
- **Summary/Report schemas** - Aggregated data structures for reporting endpoints

All schemas use Pydantic v2 with `from_attributes = True` for SQLAlchemy ORM compatibility.

## Key Files

| File | Purpose | Primary Schemas |
|------|---------|-----------------|
| `user.py` | User authentication & profile | `UserRegister`, `UserLogin`, `UserResponse`, `TokenResponse`, `TokenRefresh`, `PinChange` |
| `transaction.py` | Financial transaction validation | `TransactionCreate`, `TransactionUpdate`, `TransactionResponse`, `TransactionFilter` |
| `asset.py` | Asset management schemas | `AssetCreate`, `AssetUpdate`, `AssetResponse`, `AssetSummary`, `AssetType` enum |
| `budget.py` | Budget management | `BudgetCreate`, `BudgetUpdate`, `BudgetResponse` |
| `category.py` | Transaction categories | `CategoryCreate`, `CategoryUpdate`, `CategoryResponse`, `CategoryType` enum |
| `currency.py` | Currency definitions | `CurrencyCreate`, `CurrencyUpdate`, `CurrencyResponse` |
| `report.py` | Report data structures | `MonthlyTrendResponse`, `CategoryRatioResponse`, `BudgetVsActualResponse`, `AssetForecastResponse` |
| `__init__.py` | Public exports | All schemas via wildcard imports |

## Schema Patterns

### Create vs Response Pattern

Each domain entity follows a consistent pattern:

**Create Schema** - Input validation for POST requests
```python
class TransactionCreate(BaseModel):
    category_id: UUID          # Required field
    type: CategoryType         # Enum validation
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    currency_code: str = Field(..., max_length=3)
    date: date
    memo: Optional[str] = None # Optional with default None
    is_fixed: bool = False     # Boolean with default
```

**Response Schema** - Output serialization with metadata
```python
class TransactionResponse(BaseModel):
    id: UUID                   # System-generated ID
    user_id: UUID             # Ownership tracking
    category_id: UUID
    type: CategoryType
    amount: Decimal
    currency_code: str
    date: date
    memo: Optional[str]
    is_fixed: bool
    created_at: datetime       # Audit timestamp
    updated_at: datetime       # Audit timestamp

    class Config:
        from_attributes = True # ORM compatibility
```

**Update Schema** - Partial updates with all optional fields
```python
class TransactionUpdate(BaseModel):
    category_id: Optional[UUID] = None
    type: Optional[CategoryType] = None
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    # All fields optional
```

### Filter Schema Pattern

Query parameter validation for list/search operations:

```python
class TransactionFilter(BaseModel):
    type: Optional[CategoryType] = None         # Filter by type
    category_id: Optional[UUID] = None          # Filter by category
    start_date: Optional[date] = None           # Date range start
    end_date: Optional[date] = None             # Date range end
    is_fixed: Optional[bool] = None             # Fixed vs variable
    currency_code: Optional[str] = None         # Currency filter
```

All fields are optional - filters are ANDed together in endpoints.

### Summary/Report Pattern

Aggregated data for reporting endpoints:

```python
class MonthlyTrendResponse(BaseModel):
    base_currency: str              # Conversion reference
    data: list[MonthlyTrendItem]    # Collection of trend items
```

Summary schemas typically:
- Include `base_currency` for multi-currency calculations
- Use nested items lists for structured data
- Calculate percentages/ratios client-side or in service layer

## Validation Patterns

### Field Constraints

**Decimal Fields** - Financial precision
```python
amount: Decimal = Field(..., gt=0, decimal_places=2)
# gt=0: Positive values only
# decimal_places=2: Currency precision
```

**String Length** - Prevent abuse
```python
pin: str = Field(..., min_length=4, max_length=20)
name: str = Field(..., max_length=100)
code: str = Field(..., max_length=3)  # Currency codes: ISO 4217
```

**Regex Patterns** - Structured formats
```python
year_month: str = Field(..., pattern=r"^\d{4}-\d{2}$")
# Enforces YYYY-MM format for budget periods
```

**Enums** - Type-safe categorical values
```python
class CategoryType(str, Enum):
    INCOME = "INCOME"
    EXPENSE = "EXPENSE"

class AssetType(str, Enum):
    CASH = "CASH"
    STOCK = "STOCK"
    OTHER = "OTHER"
```

### ORM Integration

All Response schemas use ORM config:
```python
class Config:
    from_attributes = True  # Pydantic v2 syntax
    # Maps SQLAlchemy object attributes to schema fields
```

Enables seamless conversion:
```python
# In route handler
transaction = await db.get(Transaction, id)
return TransactionResponse.model_validate(transaction)
# Automatically maps transaction.created_at → response.created_at
```

### Optional vs Required

**Required fields** - Use `Field(...)` or bare type
```python
amount: Decimal = Field(..., gt=0, decimal_places=2)
category_id: UUID  # Implicitly required
```

**Optional fields** - Default to None
```python
memo: Optional[str] = None
type: Optional[CategoryType] = None
annual_rate: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
```

## Entity Schemas

### User (user.py)

- **UserRegister** - PIN-based registration (no password)
- **UserLogin** - UUID + PIN authentication
- **UserResponse** - User profile with currency preference
- **TokenResponse** - Bearer token pair (access + refresh)
- **TokenRefresh** - Refresh token rotation
- **PinChange** - PIN change with old PIN verification

### Transaction (transaction.py)

- **TransactionCreate** - Expense/Income entry with date and category
- **TransactionUpdate** - Partial updates to transactions
- **TransactionResponse** - Full transaction with audit fields
- **TransactionFilter** - Multi-criteria filtering (type, date range, currency)

**Key constraint:** `is_fixed` flag distinguishes fixed expenses for forecasting.

### Asset (asset.py)

- **AssetType** enum: CASH, STOCK, OTHER
- **AssetCreate** - Asset registration with valuation
- **AssetUpdate** - Update value and annual growth rate
- **AssetResponse** - Full asset record with timestamps
- **AssetSummary** - Aggregated totals by type and currency

**Note:** `annual_rate` field supports forecasting calculations.

### Budget (budget.py)

- **BudgetCreate** - Monthly budget with optional category scope
  - `category_id = None` means total monthly budget
  - `category_id = UUID` means category-specific budget
- **BudgetUpdate** - Update amount and/or currency
- **BudgetResponse** - Budget record with year_month validation

**Format:** `year_month` enforced as YYYY-MM string.

### Category (category.py)

- **CategoryType** enum: INCOME, EXPENSE
- **CategoryCreate** - Custom category with optional icon
- **CategoryUpdate** - Update name and icon
- **CategoryResponse** - Full category with system flag
  - `is_system: bool` - Distinguishes system vs user-defined categories
  - `user_id: Optional[UUID]` - NULL for system categories

### Currency (currency.py)

- **CurrencyCreate** - New currency definition
- **CurrencyUpdate** - Update exchange rate only
- **CurrencyResponse** - Currency info with exchange rate

**Note:** No `CurrencyCreate` export in `__init__.py` - currencies managed by admin only.

### Report (report.py)

**MonthlyTrendResponse**
- Tracks income/expense/net by month
- Used for trend analysis and forecasting

**CategoryRatioResponse**
- Category-level expense breakdown
- Includes calculated percentages

**BudgetVsActualResponse**
- Budget vs actual spending comparison
- Identifies overspend categories
- Includes total budget summary

**AssetForecastResponse**
- Projects asset growth based on fixed/variable income/expenses
- `forecast_months`: Number of months projected
- `monthly_*`: Calculated averages/totals

## Common Patterns & Best Practices

### Decimal for Financial Data

Always use `Decimal` type for monetary amounts:
```python
from decimal import Decimal
amount: Decimal = Field(..., gt=0, decimal_places=2)
```

Protects against floating-point precision errors in financial calculations.

### UUID for Primary Keys

All entity IDs use UUID type:
```python
from uuid import UUID
id: UUID  # Can be validated without database lookup
```

### Datetime Timestamps

Response schemas include audit metadata:
```python
created_at: datetime  # Record creation time
updated_at: datetime  # Last modification time
```

Auto-set in database models, included in responses for consistency tracking.

### Optional User Reference

Categories can be system-wide or user-specific:
```python
user_id: Optional[UUID]  # NULL = system category
```

### Field Validation Order

Pydantic validates in definition order. Place constraints on complex fields:
```python
amount: Decimal = Field(..., gt=0, decimal_places=2)  # Validation first
memo: Optional[str] = None                           # Simple fields after
```

## Export & Usage

All schemas exported from `__init__.py`:
```python
from app.schemas import (
    UserResponse,
    TransactionCreate,
    BudgetResponse,
    # ... etc
)
```

Enable clean imports in route handlers and service layers.

## Integration Points

| Layer | Usage |
|-------|-------|
| **Routes** | Import schemas for request/response type hints |
| **Services** | Validate input with Create/Update schemas |
| **Database** | Convert ORM objects using Response schemas |
| **CLI/Tests** | Use schema validators for data fixtures |

## Version Notes

- **Pydantic v2** syntax: `from_attributes` (not `orm_mode`)
- **Python 3.10+** required: Type hints (`Optional[T]`, `dict[K, V]`)
- All schemas validate on instantiation - no manual validation needed

