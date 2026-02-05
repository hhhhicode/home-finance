<!-- Parent: ../AGENTS.md -->

# SQLAlchemy ORM Models

## Purpose

Defines the complete database schema for the Home Finance application using SQLAlchemy 2.0 declarative models. All models use async-compatible patterns with PostgreSQL UUID primary keys, automatic timestamps, and relationship cascade behavior for data integrity.

**Key Characteristics:**
- **Declarative ORM:** SQLAlchemy 2.0 with type-annotated `Mapped` columns
- **UUID Primary Keys:** All entities except Currency use auto-generated UUIDs
- **Automatic Timestamps:** `created_at` and `updated_at` on all models except Category (no `updated_at`)
- **User Isolation:** Multi-tenant design with user_id foreign keys
- **Enums:** CategoryType (INCOME/EXPENSE), AssetType (CASH/STOCK/OTHER)
- **Decimal Money:** All monetary amounts use `Numeric(15, 2)` for precision
- **Cascade Deletes:** Orphan deletion for data consistency

---

## Key Files Reference

| File | Model | Purpose | Key Fields |
|------|-------|---------|-----------|
| **user.py** | `User` | User account with authentication | `id` (UUID), `pin_hash`, `default_currency` |
| **transaction.py** | `Transaction` | Income/expense transaction records | `id`, `user_id`, `category_id`, `type`, `amount`, `date`, `is_fixed` |
| **asset.py** | `Asset` + `AssetType` | Bank accounts, investments, assets | `id`, `user_id`, `type` (CASH/STOCK/OTHER), `current_value`, `annual_rate` |
| **budget.py** | `Budget` | Budget planning by category and month | `id`, `user_id`, `category_id`, `year_month` (YYYY-MM) |
| **category.py** | `Category` + `CategoryType` | Transaction categories (system + custom) | `id`, `user_id`, `name`, `type` (INCOME/EXPENSE), `is_system`, `icon` |
| **currency.py** | `Currency` | Currency reference data | `code` (primary key), `name`, `symbol`, `exchange_rate` |
| **__init__.py** | - | Package exports | `User`, `Category`, `Transaction`, `Asset`, `Budget`, `Currency` |

---

## Entity Relationship Diagram

```
┌─────────────┐
│   User      │
│  (root)     │
├─────────────┤
│ id (UUID)   │
│ pin_hash    │
│ default_... │
│ created_at  │
│ updated_at  │
└──────┬──────┘
       │ cascade delete
       ├────────────────┬────────────────┬──────────────────┐
       │                │                │                  │
       ▼                ▼                ▼                  ▼
┌─────────────┐ ┌──────────────┐ ┌─────────────┐ ┌──────────────┐
│ Category    │ │ Transaction  │ │ Asset       │ │ Budget       │
├─────────────┤ ├──────────────┤ ├─────────────┤ ├──────────────┤
│ id (UUID)   │ │ id (UUID)    │ │ id (UUID)   │ │ id (UUID)    │
│ user_id*    │ │ user_id*     │ │ user_id*    │ │ user_id*     │
│ name        │ │ category_id* │ │ name        │ │ category_id* │
│ type (enum) │ │ type (enum)  │ │ type (enum) │ │ year_month   │
│ is_system   │ │ amount       │ │ curr_value  │ │ amount       │
│ icon        │ │ currency_... │ │ annual_rate │ │ currency_... │
│ created_at  │ │ date         │ │ memo        │ │ created_at   │
└────┬────────┘ │ memo         │ │ created_at  │ │ updated_at   │
     │          │ is_fixed     │ │ updated_at  │ └──────────────┘
     │          │ created_at   │ └─────────────┘
     │          │ updated_at   │
     │          └──────┬───────┘
     │                 │
     │                 ├─────────┬──────────────────┐
     │                 │         │                  │
     │                 ▼         ▼                  ▼
     │          ┌──────────────┐ ┌─────────────┐   (Category)
     └─────────▶│ Currency     │ │ Currency    │
                │ (3-letter)   │ │ (3-letter)  │
                └──────────────┘ └─────────────┘

* = Foreign Key (required)
```

---

## Model Details

### User Model (`user.py`)

**Purpose:** Root entity representing a user account with PIN-based authentication.

**Schema:**
```python
class User(Base):
    __tablename__ = "users"

    id: UUID                   # Primary key (auto-generated)
    pin_hash: str             # Bcrypt hash of PIN (from security.py)
    default_currency: str     # ISO 4217 code (e.g., "KRW", "USD")
    created_at: datetime      # Auto-set on insert
    updated_at: datetime      # Auto-updated on any change
```

**Relationships:**
- `categories`: One-to-many with Category (cascade delete-orphan)
- `transactions`: One-to-many with Transaction (cascade delete-orphan)
- `assets`: One-to-many with Asset (cascade delete-orphan)
- `budgets`: One-to-many with Budget (cascade delete-orphan)

**Important Notes:**
- PIN is never stored in plaintext—always hashed with bcrypt
- `default_currency` is a string code (not FK to Currency), allows flexibility for deleted currencies
- Cascade delete orphans ensures no orphaned transactions when user deleted

**Usage:**
```python
# In auth_service.py
user = User(pin_hash=hash_pin("1234"), default_currency="KRW")
db.add(user)
await db.commit()
```

---

### Transaction Model (`transaction.py`)

**Purpose:** Record of income or expense transactions with category, amount, and date.

**Schema:**
```python
class Transaction(Base):
    __tablename__ = "transactions"

    id: UUID                      # Primary key
    user_id: UUID                 # Foreign key → users.id (required)
    category_id: UUID             # Foreign key → categories.id (required)
    type: CategoryType            # Enum: INCOME or EXPENSE
    amount: Decimal(15, 2)        # Transaction amount (always positive)
    currency_code: str(3)         # Foreign key → currencies.code (required)
    date: date                    # Transaction date
    memo: str | None              # Optional notes
    is_fixed: bool                # True if recurring/fixed amount
    created_at: datetime          # Auto-set on insert
    updated_at: datetime          # Auto-updated on any change
```

**Enums:**
- `CategoryType.INCOME`: Money coming in
- `CategoryType.EXPENSE`: Money going out

**Relationships:**
- `user`: Back-reference to User (read-only)
- `category`: Back-reference to Category (read-only)
- `currency`: Back-reference to Currency (read-only)

**Constraints:**
- `amount` must be positive (sign determined by `type`)
- `currency_code` must exist in currencies table
- `category_id` must belong to user's categories
- `date` is the transaction date (not created_at)

**Usage:**
```python
# In transaction_service.py
transaction = Transaction(
    user_id=user_id,
    category_id=category_id,
    type=CategoryType.EXPENSE,
    amount=Decimal("50.00"),
    currency_code="KRW",
    date=date.today(),
    memo="Lunch"
)
db.add(transaction)
await db.commit()
```

**Common Queries:**
```python
# All transactions for user in date range
stmt = select(Transaction).where(
    and_(
        Transaction.user_id == user_id,
        Transaction.date.between(start_date, end_date)
    )
)
result = await db.execute(stmt)
transactions = list(result.scalars().all())

# Fixed transactions (recurring)
stmt = select(Transaction).where(
    and_(
        Transaction.user_id == user_id,
        Transaction.is_fixed == True
    )
)
```

---

### Asset Model (`asset.py`)

**Purpose:** Track bank accounts, investments, and other assets with current value and annual rate of return.

**Enums:**
```python
class AssetType(str, enum.Enum):
    CASH = "CASH"      # Bank account, cash on hand
    STOCK = "STOCK"    # Investment portfolio
    OTHER = "OTHER"    # Real estate, vehicles, etc.
```

**Schema:**
```python
class Asset(Base):
    __tablename__ = "assets"

    id: UUID                      # Primary key
    user_id: UUID                 # Foreign key → users.id (required)
    name: str(100)                # Asset name (e.g., "Savings Account")
    type: AssetType               # Enum: CASH, STOCK, or OTHER
    current_value: Decimal(15, 2) # Current value in currency
    currency_code: str(3)         # Foreign key → currencies.code (required)
    annual_rate: Decimal(5, 2)    # Annual return rate (0-100%, default 0.00)
    memo: str | None              # Optional notes
    created_at: datetime          # Auto-set on insert
    updated_at: datetime          # Auto-updated on any change
```

**Relationships:**
- `user`: Back-reference to User (read-only)
- `currency`: Back-reference to Currency (read-only)

**Constraints:**
- `annual_rate` is optional, defaults to 0.00
- `name` max 100 characters
- `current_value` uses Numeric(15, 2) for precision

**Usage:**
```python
# In asset_service.py
asset = Asset(
    user_id=user_id,
    name="Savings Account",
    type=AssetType.CASH,
    current_value=Decimal("10000.00"),
    currency_code="KRW",
    annual_rate=Decimal("2.50")
)
db.add(asset)
await db.commit()
```

**Common Patterns:**
```python
# Update asset value
asset.current_value = Decimal("11000.00")
await db.commit()
await db.refresh(asset)

# List all assets for user
stmt = select(Asset).where(Asset.user_id == user_id)
result = await db.execute(stmt)
assets = list(result.scalars().all())
```

---

### Budget Model (`budget.py`)

**Purpose:** Define spending limits for categories on a per-month basis.

**Schema:**
```python
class Budget(Base):
    __tablename__ = "budgets"

    id: UUID                      # Primary key
    user_id: UUID                 # Foreign key → users.id (required)
    category_id: UUID | None      # Foreign key → categories.id (nullable for whole-user budgets)
    year_month: str(7)            # Format: "YYYY-MM" (e.g., "2026-02")
    amount: Decimal(15, 2)        # Budget limit
    currency_code: str(3)         # Foreign key → currencies.code (required)
    created_at: datetime          # Auto-set on insert
    updated_at: datetime          # Auto-updated on any change
```

**Constraints:**
- `category_id` is nullable: NULL means budget for entire user, non-NULL means per-category budget
- `year_month` must be in YYYY-MM format (not validated at DB level, validate in schema)
- One row per (user, category_id, year_month) combination

**Relationships:**
- `user`: Back-reference to User (read-only)
- `category`: Back-reference to Category (read-only, only if category_id not NULL)
- `currency`: Back-reference to Currency (read-only)

**Usage:**
```python
# In budget_service.py
# Per-category budget
budget = Budget(
    user_id=user_id,
    category_id=category_id,
    year_month="2026-02",
    amount=Decimal("500000.00"),
    currency_code="KRW"
)
db.add(budget)

# All-user budget (no category restriction)
overall_budget = Budget(
    user_id=user_id,
    category_id=None,
    year_month="2026-02",
    amount=Decimal("3000000.00"),
    currency_code="KRW"
)
db.add(overall_budget)
await db.commit()
```

**Common Queries:**
```python
# Get budget for specific category and month
stmt = select(Budget).where(
    and_(
        Budget.user_id == user_id,
        Budget.category_id == category_id,
        Budget.year_month == "2026-02"
    )
)
result = await db.execute(stmt)
budget = result.scalar_one_or_none()

# Get all budgets for a month
stmt = select(Budget).where(
    and_(
        Budget.user_id == user_id,
        Budget.year_month == "2026-02"
    )
)
result = await db.execute(stmt)
budgets = list(result.scalars().all())
```

---

### Category Model (`category.py`)

**Purpose:** Define transaction categories (INCOME or EXPENSE) with optional system flags.

**Enums:**
```python
class CategoryType(str, enum.Enum):
    INCOME = "INCOME"
    EXPENSE = "EXPENSE"
```

**Schema:**
```python
class Category(Base):
    __tablename__ = "categories"

    id: UUID                      # Primary key
    user_id: UUID | None          # Foreign key → users.id (nullable for system categories)
    name: str(50)                 # Category name (e.g., "Salary", "Food")
    type: CategoryType            # Enum: INCOME or EXPENSE
    is_system: bool               # True if system-provided, False if user-created
    icon: str | None              # Optional emoji or icon code (e.g., "🍕")
    created_at: datetime          # Auto-set on insert (no updated_at!)
```

**Important Notes:**
- **No `updated_at` field** - categories are not meant to be updated
- `user_id` is nullable: NULL for system categories, non-NULL for user-created
- `is_system` should be True when user_id is NULL
- `icon` is optional text field for emoji/icon reference

**Relationships:**
- `user`: Back-reference to User (read-only, only if user_id not NULL)
- `transactions`: One-to-many with Transaction
- `budgets`: One-to-many with Budget

**Usage:**
```python
# In category_service.py
# System category (provided by app)
system_category = Category(
    user_id=None,
    name="Salary",
    type=CategoryType.INCOME,
    is_system=True,
    icon="💰"
)
db.add(system_category)

# User category (custom)
user_category = Category(
    user_id=user_id,
    name="Groceries",
    type=CategoryType.EXPENSE,
    is_system=False,
    icon="🛒"
)
db.add(user_category)
await db.commit()
```

**Common Queries:**
```python
# Get all categories available to user (system + their own)
stmt = select(Category).where(
    or_(
        Category.is_system == True,
        Category.user_id == user_id
    )
)
result = await db.execute(stmt)
categories = list(result.scalars().all())

# Get user's custom categories
stmt = select(Category).where(
    and_(
        Category.user_id == user_id,
        Category.is_system == False
    )
)
result = await db.execute(stmt)
user_categories = list(result.scalars().all())
```

---

### Currency Model (`currency.py`)

**Purpose:** Reference table for supported currencies with exchange rates.

**Schema:**
```python
class Currency(Base):
    __tablename__ = "currencies"

    code: str(3)                  # Primary key: ISO 4217 code (e.g., "USD", "KRW")
    name: str(50)                 # Full name (e.g., "Korean Won")
    symbol: str(5)                # Symbol (e.g., "₩", "$")
    exchange_rate: Decimal(10, 4) # Exchange rate relative to base (usually USD)
    updated_at: datetime          # Last rate update time
```

**Important Notes:**
- `code` is the primary key (no UUID)
- `exchange_rate` typically relative to USD (1 USD = X currency)
- `updated_at` has no `created_at` - represents rate update time only
- No user_id field - global reference data

**Relationships:**
- `transactions`: One-to-many with Transaction (FK on currency_code)
- `assets`: One-to-many with Asset (FK on currency_code)
- `budgets`: One-to-many with Budget (FK on currency_code)

**Seed Data (typically hardcoded or loaded from migration):**
```python
currencies = [
    Currency(code="KRW", name="Korean Won", symbol="₩", exchange_rate=Decimal("1200.0000")),
    Currency(code="USD", name="US Dollar", symbol="$", exchange_rate=Decimal("1.0000")),
    Currency(code="EUR", name="Euro", symbol="€", exchange_rate=Decimal("0.9200")),
    Currency(code="JPY", name="Japanese Yen", symbol="¥", exchange_rate=Decimal("140.0000")),
]
```

**Usage:**
```python
# In currency_service.py or as reference
stmt = select(Currency).where(Currency.code == "KRW")
result = await db.execute(stmt)
currency = result.scalar_one()

# Convert amount using exchange rate
# E.g., convert 1000 KRW to USD
krw = await db.execute(select(Currency).where(Currency.code == "KRW"))
usd = await db.execute(select(Currency).where(Currency.code == "USD"))
krw_rate = krw.scalar_one().exchange_rate
usd_rate = usd.scalar_one().exchange_rate
amount_in_usd = 1000 * (krw_rate / usd_rate)
```

---

## Common Patterns

### UUID Primary Keys

All models except Currency use auto-generated UUIDs:

```python
id: Mapped[uuid.UUID] = mapped_column(
    UUID(as_uuid=True),
    primary_key=True,
    default=uuid.uuid4
)
```

**Advantages:**
- Globally unique, no collision risk
- Can generate IDs without database round-trip
- Better for distributed systems

### Automatic Timestamps

Timestamps are managed by the database, not application:

```python
created_at: Mapped[datetime] = mapped_column(
    DateTime,
    default=datetime.utcnow
)
updated_at: Mapped[datetime] = mapped_column(
    DateTime,
    default=datetime.utcnow,
    onupdate=datetime.utcnow
)
```

**Pattern:**
- `created_at`: Set once on insert, never changes
- `updated_at`: Set on insert, updated on any column change

**Usage:**
```python
# After commit, timestamps are populated from DB
await db.commit()
await db.refresh(user)  # Fetch latest values from DB
print(user.created_at)  # Now has value
```

### Foreign Keys & Relationships

Define foreign keys with explicit relationship navigation:

```python
user_id: Mapped[uuid.UUID] = mapped_column(
    UUID(as_uuid=True),
    ForeignKey("users.id"),
    nullable=False
)
user = relationship("User", back_populates="transactions")
```

**Cascade Behavior:**
- User → children use `cascade="all, delete-orphan"` (deleting user deletes transactions)
- Children → Currency use no cascade (currency is reference data)

### Decimal for Money

Always use `Numeric(15, 2)` for monetary amounts:

```python
amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
```

**Why Decimal?**
- Float has rounding errors for money (0.1 + 0.2 ≠ 0.3)
- Decimal provides exact decimal arithmetic
- (15, 2) = 15 total digits, 2 after decimal = up to 999,999,999,999.99

### Enums

SQLAlchemy automatically handles enum mapping:

```python
type: Mapped[CategoryType] = mapped_column(Enum(CategoryType), nullable=False)

# Querying
stmt = select(Transaction).where(Transaction.type == CategoryType.EXPENSE)
```

**Storage:** Stored as VARCHAR in PostgreSQL, mapped to Python enum

### Nullable Foreign Keys

Some models have optional relationships:

```python
category_id: Mapped[uuid.UUID | None] = mapped_column(
    UUID(as_uuid=True),
    ForeignKey("categories.id"),
    nullable=True
)
```

**Use Cases:**
- Budget without category = global budget
- Category without user = system category

---

## Data Isolation & User Filtering

**Critical Pattern:** Always filter by `user_id` in queries to prevent data leaks.

```python
# WRONG - returns other users' transactions
stmt = select(Transaction).where(Transaction.id == transaction_id)

# CORRECT - ensures user owns this transaction
stmt = select(Transaction).where(
    and_(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id
    )
)
result = await db.execute(stmt)
transaction = result.scalar_one_or_none()
if not transaction:
    raise HTTPException(status_code=404)
```

---

## Async Patterns

All database operations are async and must be awaited:

```python
# Adding objects
user = User(...)
db.add(user)
await db.commit()           # MUST await
await db.refresh(user)      # MUST await - fetch generated IDs/timestamps

# Querying
result = await db.execute(stmt)  # MUST await
items = result.scalars().all()

# Updating
item.field = new_value
await db.commit()  # MUST await

# Deleting
db.delete(item)
await db.commit()  # MUST await
```

---

## Schema Definition Notes

### SQLAlchemy 2.0 Declarative Style

```python
from sqlalchemy.orm import Mapped, mapped_column

class Model(Base):
    __tablename__ = "table_name"

    # Type annotation style (modern SQLAlchemy 2.0)
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    optional_field: Mapped[str | None] = mapped_column(String(255), nullable=True)
```

**Advantages:**
- Type hints are accurate and enable IDE autocomplete
- Column definitions are explicit and readable
- Python 3.10+ with type annotations

### Import Structure

```python
import uuid
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import String, DateTime, Date, Numeric, Enum, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
```

**Key Points:**
- `UUID` from `sqlalchemy.dialects.postgresql` for native UUID type
- `Mapped` and `mapped_column` from `sqlalchemy.orm` for type annotations
- `Base` from `app.database` (declarative base)

---

## Creating New Models

**Checklist:**

1. **Define in a new file** (e.g., `new_model.py`)
2. **Import in `__init__.py`** and add to `__all__`
3. **Add to relationship backrefs** on related models
4. **Include created_at/updated_at** (except reference data)
5. **Add updated_at onupdate** if model is mutable
6. **Use Decimal for money**, String/Enum for enums
7. **Add user_id if multi-tenant**, filter in queries
8. **Test with in-memory SQLite** before production

**Example:**

```python
# new_model.py
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class NewModel(Base):
    __tablename__ = "new_models"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="new_models")

# __init__.py
from app.models.new_model import NewModel
__all__ = [..., "NewModel"]

# user.py - add relationship
new_models = relationship("NewModel", back_populates="user", cascade="all, delete-orphan")
```

---

## Testing Models

**In-memory SQLite for tests:**

```python
# conftest.py
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.database import Base
from app.models import User, Transaction, Category, Currency

@pytest.fixture
async def test_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = async_sessionmaker(engine, class_=AsyncSession)
    yield async_session

    await engine.dispose()

# test_models.py
async def test_user_creation(test_db):
    session = test_db()
    user = User(pin_hash="hash", default_currency="KRW")
    session.add(user)
    await session.commit()

    assert user.id is not None
    assert user.created_at is not None
```

---

## AI Agent Working Instructions

### Before Querying Models

1. **Check user isolation**: All queries must filter by `user_id` (except Currency/Category system records)
2. **Verify nullable fields**: `category_id` in Budget, `user_id` in Category - handle NULL cases
3. **Use scalar_one_or_none()** for single items, never assume exists
4. **Refresh after commit** to get generated fields (IDs, timestamps)

### When Adding Model Queries

1. **Always await** database operations
2. **Use `select()` API**, not legacy `.query()`
3. **Combine conditions with `and_()`** for multiple filters
4. **Check Decimal for money**, not float
5. **Filter by user_id** to prevent data leaks

### When Creating New Models

1. **Define with type hints** using `Mapped[type]`
2. **Add relationship backrefs** on both sides
3. **Include created_at/updated_at** (with onupdate for mutable models)
4. **Add to __init__.py** exports
5. **Test with SQLite in-memory** before running on PostgreSQL

---

## Related Documentation

- **Parent:** [../AGENTS.md](../AGENTS.md) - Application architecture overview
- **Database:** [../database.py](../database.py) - SQLAlchemy engine, session factory
- **Services:** [../services/AGENTS.md](../services/AGENTS.md) - Business logic using models
- **Schemas:** [../schemas/AGENTS.md](../schemas/AGENTS.md) - Pydantic validation for models

---

**Last Updated:** 2026-02-05
**Maintained By:** Development Team
**SQLAlchemy Version:** 2.0+
**Python Version:** 3.10+
