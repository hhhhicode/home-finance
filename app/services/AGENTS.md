<!-- Parent: ../AGENTS.md -->

# Services Layer

**Purpose:** Business logic layer between API endpoints and database operations. Each service encapsulates domain-specific operations with consistent patterns for async database access, error handling, and data transformation.

**Responsibility:** Transform API requests into database operations, apply business rules, manage transactions, perform calculations, and return domain objects.

---

## Directory Structure

```
app/services/
├── __init__.py                 # Service exports
├── auth_service.py             # User authentication and token management
├── transaction_service.py       # Transaction CRUD and queries
├── asset_service.py            # Asset management and portfolio operations
├── budget_service.py           # Budget creation and tracking
├── category_service.py         # Transaction category management
├── currency_service.py         # Exchange rates and currency conversion
├── forecast_service.py         # N-month asset projections
└── report_service.py           # Analytics and reporting
```

---

## Key Files

| File | Purpose | Key Responsibilities |
|------|---------|----------------------|
| `__init__.py` | Service exports | Centralizes imports of all service classes for clean API usage |
| `auth_service.py` | Authentication | Register users, PIN-based login, JWT token generation/refresh, PIN changes, user lookup |
| `transaction_service.py` | Transaction management | CRUD for income/expense records, filtering by date/category/type, monthly aggregations, fixed transaction tracking |
| `asset_service.py` | Asset portfolio | CRUD for assets (savings, investments, real estate), portfolio summary with multi-currency conversion |
| `budget_service.py` | Budget tracking | Set monthly budgets by category, retrieve period budgets, prevent duplicate entries, update/delete budgets |
| `category_service.py` | Category management | CRUD for expense/income categories, system vs. user categories, type filtering (INCOME/EXPENSE) |
| `currency_service.py` | Currency operations | List all currencies, retrieve exchange rates, update rates, bulk rate access for calculations |
| `forecast_service.py` | Asset forecasting | Calculate N-month projections using compound interest, aggregate fixed income/expenses, variable expense averaging |
| `report_service.py` | Statistics & reporting | Monthly trend analysis, category spending ratios, budget vs. actual comparison, multi-currency aggregation |

---

## Service Patterns

### Initialization & Database Session

All services follow a consistent initialization pattern:

```python
class ServiceName:
    def __init__(self, db: AsyncSession):
        self.db = db
```

Services receive an `AsyncSession` from FastAPI dependency injection, enabling async database operations without manual session management.

### Standard CRUD Operations

Most services implement these core methods:

- `async def create(user_id: UUID, data: Schema) -> Model` - Insert and return new record
- `async def get(user_id: UUID, id: UUID) -> Model` - Single record lookup with 404 handling
- `async def list(user_id: UUID) -> list[Model]` - All user records, often with filtering
- `async def update(user_id: UUID, id: UUID, data: Schema) -> Model` - Update fields via `model_dump(exclude_unset=True)` pattern
- `async def delete(user_id: UUID, id: UUID) -> bool` - Soft or hard delete with verification

**User Isolation:** All queries include `where(Model.user_id == user_id)` to ensure multi-tenant safety.

**Error Handling:** Missing records raise `HTTPException(status_code=404)` with descriptive messages.

### Async/Await Pattern

All database operations use async SQLAlchemy:

```python
result = await self.db.execute(select(Model).where(...))
item = result.scalar_one_or_none()  # Single record
items = list(result.scalars().all())  # Multiple records
```

**Commit Flow:**
1. Create model instance or modify existing
2. `await self.db.commit()` - Persist to database
3. `await self.db.refresh(model)` - Reload to get server-generated fields (timestamps, IDs)

### Validation & Constraints

- **Duplicate Prevention:** BudgetService checks `(user_id, year_month, category_id)` uniqueness before insert
- **System Category Protection:** CategoryService prevents modification/deletion of system categories
- **Ownership Verification:** All operations verify `resource.user_id == user_id` before mutations
- **Type Safety:** PIN hashing via `hash_pin()` and verification via `verify_pin()` hide cryptographic details

### Multi-Currency Conversion

Services that aggregate across currencies use a consistent pattern:

```python
rates = await self.get_exchange_rates()  # dict[str, Decimal]
converted = convert_currency(amount, from_code, to_code, rates)
```

Exchange rates are fetched once per operation to minimize database queries.

---

## Key Algorithms

### Compound Interest Forecasting (ForecastService.calculate_forecast)

**Purpose:** Project asset values and net worth N months into the future.

**Algorithm:**

1. **Asset Growth:** For each asset, calculate monthly compound growth:
   ```
   monthly_rate = annual_rate / 12 / 100
   future_value = current_value * (1 + monthly_rate)^month
   ```

2. **Cash Flow:** Calculate cumulative monthly surplus/deficit:
   ```
   monthly_cashflow = (fixed_income - fixed_expense - avg_variable_expense)
   cumulative_cashflow = monthly_cashflow * month_number
   ```

3. **Projection:** Combine asset appreciation with cash flow:
   ```
   projected_assets = asset_value + cumulative_cashflow
   ```

**Key Features:**
- Uses `Decimal` for precision (financial calculations)
- Converts all assets to `base_currency` before summing
- Variable expenses averaged over 6 months to smooth irregularities
- Returns month-by-month forecast showing progression

**Example:** $10,000 at 5% annual in USD, +$500/month surplus
- Month 1: Asset = $10,041.67 + $500 = $10,541.67
- Month 6: Asset = $10,250.21 + $3,000 = $13,250.21
- Month 12: Asset = $10,510.66 + $6,000 = $16,510.66

### Monthly Aggregation (TransactionService.get_monthly_totals)

**Purpose:** Sum income/expense transactions for a specific month.

**Algorithm:**

1. Parse `year_month` string: `"2024-01"` → `year=2024, month=1`
2. Calculate date range:
   ```
   start_date = date(year, month, 1)         # 1st of month
   end_date = date(year+1, 1, 1) or (year, month+1, 1)  # 1st of next month
   ```
3. Query transactions: `where(date >= start_date AND date < end_date)`
4. Sum amounts by type (INCOME/EXPENSE)

**Edge Case:** December → rolls over to January of next year

### Category Ratio Calculation (ReportService.get_category_ratio)

**Purpose:** Show spending distribution across expense categories.

**Algorithm:**

1. Query all EXPENSE transactions in date range
2. Group by category, sum amounts in base currency
3. Calculate percentage: `(category_amount / total_expense) * 100`
4. Sort by amount (descending) and return with percentages

**Precision:** Percentages rounded to 2 decimal places. Division by zero handled gracefully (0% for empty categories).

### Budget vs. Actual (ReportService.get_budget_vs_actual)

**Purpose:** Compare planned vs. actual spending by category.

**Algorithm:**

1. Fetch all budgets for month (keyed by `category_id`)
2. Fetch all actual expenses in month
3. For each category:
   - Calculate actual spending
   - Lookup budget amount
   - Compute difference: `budget - actual`
   - Calculate percentage: `(actual / budget) * 100`
   - Flag `is_over_budget` if actual > budget
4. Include special row for total budget (`category_id = None`)

**Features:**
- Handles categories with budget but no actual (shows 0% used)
- Handles categories with actual but no budget (shows budget = 0)
- Multi-currency: Converts all amounts to base currency

---

## Data Dependencies

### Service Interactions

- **AuthService** → User model (no other service dependencies)
- **CategoryService** → Standalone (used by TransactionService, BudgetService, ReportService)
- **CurrencyService** → Standalone (used by AssetService, ForecastService, ReportService)
- **TransactionService** → Category, Currency (for filtering/conversion)
- **AssetService** → Currency (for portfolio summary)
- **BudgetService** → Category (implicit via schema), Currency (for reporting)
- **ForecastService** → Asset, Transaction, Currency (core dependencies)
- **ReportService** → Transaction, Budget, Category, Currency (all aggregation)

### Database Access Patterns

| Service | Query Complexity | Typical Operations |
|---------|------------------|-------------------|
| AuthService | Low | Single record lookups by ID |
| CategoryService | Low | Filter by user_id + type, order by name |
| CurrencyService | Very Low | List all, get by code, update rate |
| TransactionService | High | Range queries, filters on 5+ fields, aggregations |
| AssetService | Medium | User's assets, portfolio summarization |
| BudgetService | Medium | Uniqueness checks, monthly lookups |
| ForecastService | Very High | Multiple asset/transaction queries, computations |
| ReportService | Very High | Complex grouping, multi-table joins, aggregations |

---

## Error Handling

All services use consistent HTTPException responses:

| Status Code | Scenario | Example |
|-------------|----------|---------|
| 404 | Resource not found | "User not found", "Transaction not found" |
| 401 | Authentication failed | "Invalid PIN", "Invalid token type" |
| 400 | Invalid input | "Budget already exists for this month" |
| 403 | Permission denied | "Cannot modify system category", "Not authorized" |

**Pattern:**
```python
if not resource:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Descriptive message"
    )
```

---

## Testing Considerations

### Unit Test Scope

- **AuthService:** PIN hashing, token generation, user lookups
- **CRUD Services:** Create/read/update/delete operations with user isolation
- **Calculation Services:** Forecasting formulas, aggregation logic, currency conversion

### Integration Test Scope

- **ForecastService:** End-to-end with multiple assets, transactions
- **ReportService:** Multi-month trends, category ratios with mixed currencies
- **Budget tracking:** Concurrent budget updates, month-end totals

### Mock Requirements

- Database session (AsyncSession)
- Exchange rate lookups (CurrencyService)
- Date calculations (use fixed dates, not `date.today()`)

---

## Performance Notes

1. **N+1 Query Prevention:** Services fetch exchange rates once per operation, not per-record
2. **Index Requirements:**
   - `(user_id, date)` on Transaction
   - `(user_id, year_month, category_id)` on Budget
   - `(user_id)` on Asset, Category
3. **Pagination:** TransactionService supports `skip`/`limit` for large result sets
4. **Bulk Conversions:** Multi-currency operations batch currency lookups

---

## Integration with API Layer

Services are injected via FastAPI dependencies:

```python
@router.get("/assets/")
async def list_assets(user_id: UUID = Depends(...), db: AsyncSession = Depends(get_db)):
    service = AssetService(db)
    return await service.list(user_id)
```

Each route handler instantiates the required service with the database session, maintaining clean separation of concerns.
