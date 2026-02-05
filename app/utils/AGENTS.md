<!-- Parent: ../AGENTS.md -->

# Utility Functions - Security & Currency

## Purpose

Shared utility modules providing core functionality for authentication (PIN hashing, JWT token management) and financial data operations (currency conversion). These utilities are used across the application's API routes and services to ensure consistent security handling and currency calculations.

**Key Characteristics:**
- PIN hashing using bcrypt for secure credential storage
- JWT token creation and validation with role separation (access/refresh tokens)
- HTTP Bearer authentication integration with FastAPI
- Currency conversion with configurable exchange rates
- Support for multi-currency financial calculations

---

## Directory Structure

```
utils/
├── __init__.py           # Package initialization (empty)
├── security.py           # JWT tokens, PIN hashing, auth dependency
├── currency.py           # Currency conversion utilities
└── AGENTS.md             # This file
```

---

## Key Files Reference

| File | Purpose | Key Exports |
|------|---------|-------------|
| **security.py** | PIN hashing with bcrypt, JWT token generation/validation, HTTP Bearer auth dependency | `hash_pin()`, `verify_pin()`, `create_access_token()`, `create_refresh_token()`, `decode_token()`, `get_current_user_id()` |
| **currency.py** | Currency conversion with KRW-based exchange rates, multi-currency aggregation | `DEFAULT_RATES`, `convert_currency()`, `get_total_in_base_currency()` |
| **__init__.py** | Package initialization | (empty) |

---

## Security Module (security.py)

### Overview

Handles all authentication and credential security:
- PIN hashing for user login credentials
- JWT token generation (access and refresh tokens)
- Token validation and decoding
- FastAPI Bearer authentication dependency

### PIN Hashing

Uses bcrypt via `passlib.context.CryptContext`:

```python
from app.utils.security import hash_pin, verify_pin

# Hash PIN during user registration
hashed = hash_pin("1234")  # Returns bcrypt hash string

# Verify PIN during login
is_valid = verify_pin("1234", hashed)  # Returns True/False
```

**Key Points:**
- bcrypt automatically salts hashes
- Hashing is slow by design (prevents brute force)
- Never store plain-text PINs
- Always use `verify_pin()` for comparison (timing-safe)

### JWT Token Management

#### Access Tokens

Short-lived tokens for API requests (default: 30 minutes):

```python
from app.utils.security import create_access_token
import uuid

user_id = uuid.uuid4()
token = create_access_token(user_id)

# Token contains:
# {
#   "sub": "user_id_as_string",
#   "type": "access",
#   "exp": expiration_timestamp
# }
```

**Usage Pattern:**
```python
# In API endpoints
async def protected_route(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    # user_id is automatically extracted from Authorization header
    pass
```

#### Refresh Tokens

Long-lived tokens for obtaining new access tokens (default: 7 days):

```python
from app.utils.security import create_refresh_token

refresh_token = create_refresh_token(user_id)

# Token contains:
# {
#   "sub": "user_id_as_string",
#   "type": "refresh",
#   "exp": expiration_timestamp
# }
```

**Usage Pattern:**
- Client stores refresh token securely
- When access token expires, client sends refresh token to `/api/auth/refresh`
- Server validates refresh token and issues new access token

### Token Validation

```python
from app.utils.security import decode_token

token = "eyJhbGc..."  # From Authorization header

try:
    payload = decode_token(token)
    user_id = payload["sub"]
    token_type = payload["type"]  # "access" or "refresh"
except HTTPException:
    # Invalid or expired token
    # Returns 401 Unauthorized
```

**Error Handling:**
- Malformed tokens → `HTTPException(401, "Could not validate credentials")`
- Expired tokens → `JWTError` caught and converted to 401
- Wrong algorithm → `JWTError` caught and converted to 401

### FastAPI Integration

#### HTTP Bearer Scheme

```python
from fastapi import Depends
from app.utils.security import get_current_user_id
import uuid

async def protected_endpoint(
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    # user_id is automatically extracted from:
    # Authorization: Bearer <token>
    return {"user_id": user_id}
```

**How it works:**
1. Client sends `Authorization: Bearer <access_token>` header
2. FastAPI's `HTTPBearer` security scheme extracts the token
3. `get_current_user_id()` dependency validates the token
4. Returns user UUID or raises 401

#### Using with Database Dependency

```python
@router.post("/items")
async def create_item(
    data: ItemCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    service = ItemService(db)
    return await service.create(user_id, data)
```

**Execution Order:**
1. `get_current_user_id` runs first → validates token → returns user UUID
2. `get_db` runs next → returns database session
3. Endpoint handler receives both
4. Service layer uses both for user-isolated operations

### Configuration Requirements

Security settings come from `config.py`:

```python
class Settings(BaseSettings):
    secret_key: str                        # Used for JWT signing
    access_token_expire_minutes: int = 30  # Access token lifetime
    refresh_token_expire_days: int = 7     # Refresh token lifetime
```

**Example .env:**
```env
SECRET_KEY=your-super-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

**Security Notes:**
- `SECRET_KEY` must be strong and random (use `openssl rand -hex 32`)
- Never commit .env to version control
- Rotate secret key requires re-issuing all tokens
- Use HTTPS in production (tokens in Authorization header)

### Common Patterns

#### Login Response

```python
# In auth service
async def login(self, pin: str) -> dict:
    user = await self.get_user_by_email(email)

    if not verify_pin(pin, user.hashed_pin):
        raise HTTPException(401, "Invalid credentials")

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }
```

#### Token Refresh

```python
@router.post("/refresh")
async def refresh_access_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    payload = decode_token(credentials.credentials)

    if payload.get("type") != "refresh":
        raise HTTPException(401, "Invalid token type")

    user_id = uuid.UUID(payload["sub"])
    new_access_token = create_access_token(user_id)

    return {
        "access_token": new_access_token,
        "token_type": "bearer"
    }
```

---

## Currency Module (currency.py)

### Overview

Handles currency conversions using fixed exchange rates (KRW-based). Supports:
- Single currency conversions (USD → EUR, etc.)
- Multi-currency aggregation (sum amounts in different currencies)
- Configurable exchange rates for testing

### Default Exchange Rates

```python
DEFAULT_RATES = {
    "KRW": Decimal("1.0"),      # Base currency
    "USD": Decimal("1350.0"),   # 1 USD = 1350 KRW
    "JPY": Decimal("9.0"),      # 1 JPY = 9 KRW
    "EUR": Decimal("1450.0"),   # 1 EUR = 1450 KRW
    "CNY": Decimal("185.0"),    # 1 CNY = 185 KRW
}
```

**Rate Format:** All rates are expressed as KRW equivalents.

### Single Currency Conversion

```python
from decimal import Decimal
from app.utils.currency import convert_currency

# Convert 100 USD to EUR
amount_eur = convert_currency(
    amount=Decimal("100"),
    from_currency="USD",
    to_currency="EUR"
)
# Returns: ~93.10 (100 USD * 1350 KRW/USD / 1450 KRW/EUR)
```

**Conversion Formula:**
```
amount_krw = amount * from_rate
result = amount_krw / to_rate
```

**Key Features:**
- Returns `Decimal` for precision (financial math)
- Quantized to 2 decimal places (`.quantize(Decimal("0.01"))`)
- Same currency returns exact amount: `convert_currency(100, "USD", "USD")` → `100.00`
- Missing rates default to 1.0 (no conversion applied)

### Multi-Currency Aggregation

```python
from decimal import Decimal
from app.utils.currency import get_total_in_base_currency

# User has assets in multiple currencies
amounts = [
    (Decimal("1000"), "USD"),   # $1,000
    (Decimal("1000"), "EUR"),   # €1,000
    (Decimal("100000"), "JPY"),  # ¥100,000
]

# Convert all to KRW
total_krw = get_total_in_base_currency(
    amounts=amounts,
    base_currency="KRW"
)
# Returns: sum of all amounts in KRW
```

**Use Cases:**
- Portfolio value in base currency
- Multi-currency account balance
- Financial reports with mixed currencies
- Budget tracking across currencies

### Custom Exchange Rates

Override default rates for testing or updates:

```python
from decimal import Decimal
from app.utils.currency import convert_currency

custom_rates = {
    "KRW": Decimal("1.0"),
    "USD": Decimal("1200.0"),   # Custom rate
    "EUR": Decimal("1300.0"),
    "JPY": Decimal("8.5"),
    "CNY": Decimal("170.0"),
}

amount = convert_currency(
    amount=Decimal("100"),
    from_currency="USD",
    to_currency="EUR",
    rates=custom_rates
)
```

**When to Use Custom Rates:**
- Testing without mocking
- Historical rate calculations
- Temporary rate updates before database integration

### Financial Precision

All currency operations use Python's `Decimal` type:

```python
from decimal import Decimal

# DO NOT use float for money
bad = 0.1 + 0.2  # 0.30000000000000004 (precision loss)

# DO use Decimal
good = Decimal("0.1") + Decimal("0.2")  # Decimal("0.3") (exact)
```

**Pattern:**
```python
# Input validation (from API)
amount: Decimal  # Pydantic parses string to Decimal

# Calculations (in services)
total = Decimal("0")
for value in values:
    total += value  # Decimal operations are precise

# Output (quantized for display)
result = total.quantize(Decimal("0.01"))  # 2 decimal places
```

### Common Patterns

#### Total Portfolio Value

```python
# In report_service.py
async def get_portfolio_value(self, user_id: UUID) -> dict:
    # Fetch user's assets
    assets = await self.db.execute(
        select(Asset).where(Asset.user_id == user_id)
    )

    # Aggregate by currency
    amounts = [
        (asset.amount, asset.currency)
        for asset in assets.scalars().all()
    ]

    # Convert to user's default currency
    user = await self.db.execute(
        select(User).where(User.id == user_id)
    )
    base_currency = user.scalar_one().default_currency

    total = get_total_in_base_currency(amounts, base_currency)

    return {
        "total": str(total),
        "currency": base_currency
    }
```

#### Currency Conversion in Transactions

```python
# In transaction_service.py
async def create_transaction(self, user_id: UUID, data: TransactionCreate):
    user = await self.get_user(user_id)

    # Convert to user's base currency for reporting
    amount_in_base = convert_currency(
        amount=data.amount,
        from_currency=data.currency,
        to_currency=user.default_currency
    )

    transaction = Transaction(
        user_id=user_id,
        amount=data.amount,
        amount_in_base=amount_in_base,
        currency=data.currency,
        type=data.type
    )

    self.db.add(transaction)
    await self.db.commit()
    await self.db.refresh(transaction)
    return transaction
```

---

## Dependencies

### External Packages

| Package | Usage | Version |
|---------|-------|---------|
| **python-jose** | JWT encoding/decoding with HS256 algorithm | Latest |
| **passlib** | PIN hashing with bcrypt backend | Latest |
| **fastapi** | HTTPBearer security scheme, Depends injection | 0.104+ |
| **pydantic** | Settings management (SECRET_KEY, token expiry) | >=2.0 |

### Internal Dependencies

| Module | Used By | Purpose |
|--------|---------|---------|
| **config.py** | security.py | Provides `Settings` with SECRET_KEY and token expiry config |
| **database.py** | Used in API routes that depend on both auth and DB | Provides `get_db()` dependency |

---

## Common Gotchas

1. **PIN verification is slow**: Bcrypt takes ~100ms intentionally (brute force protection). Don't call in loops.

2. **Token types matter**: Always check `payload.get("type")` to distinguish access vs. refresh tokens.

3. **Decimal precision**: Use `Decimal` for all currency math, not `float`. `Decimal("0.1") + Decimal("0.2")` ≠ `0.1 + 0.2`.

4. **Exchange rates are static**: These utilities use hardcoded rates. For real-time rates, integrate an external API (see future enhancements).

5. **Token expiration is UTC**: Times are in UTC (`datetime.utcnow()`). Ensure server timezone is correct.

6. **Authorization header format**: Must be `Authorization: Bearer <token>` (space between "Bearer" and token).

7. **Missing currencies**: If a currency isn't in rates, conversion defaults to 1.0 rate (no actual conversion). This may hide bugs.

---

## Testing Patterns

### Testing PIN Hashing

```python
from app.utils.security import hash_pin, verify_pin

def test_pin_hashing():
    plain_pin = "1234"
    hashed = hash_pin(plain_pin)

    # Different hashes each time (salt varies)
    assert hash_pin(plain_pin) != hashed

    # Verification works
    assert verify_pin(plain_pin, hashed) is True
    assert verify_pin("5678", hashed) is False
```

### Testing JWT Tokens

```python
from app.utils.security import create_access_token, decode_token
import uuid

def test_access_token():
    user_id = uuid.uuid4()
    token = create_access_token(user_id)

    payload = decode_token(token)
    assert payload["sub"] == str(user_id)
    assert payload["type"] == "access"
    assert "exp" in payload
```

### Testing Currency Conversion

```python
from decimal import Decimal
from app.utils.currency import convert_currency, DEFAULT_RATES

def test_conversion_same_currency():
    result = convert_currency(
        Decimal("100"),
        "USD",
        "USD"
    )
    assert result == Decimal("100.00")

def test_conversion_to_base():
    # 1 USD = 1350 KRW
    result = convert_currency(
        Decimal("1"),
        "USD",
        "KRW",
        DEFAULT_RATES
    )
    assert result == Decimal("1350.00")

def test_conversion_custom_rates():
    custom_rates = {**DEFAULT_RATES, "USD": Decimal("1000")}
    result = convert_currency(
        Decimal("1"),
        "USD",
        "KRW",
        custom_rates
    )
    assert result == Decimal("1000.00")
```

---

## AI Agent Working Instructions

### Before Using Security Functions

1. **Check authentication flow** in api/auth.py to understand token lifecycle
2. **Review config.py** for SECRET_KEY and token expiry settings
3. **Verify user isolation** - always use `get_current_user_id` dependency in protected routes
4. **Check for timing attacks** - use `verify_pin()`, never string comparison

### Before Using Currency Functions

1. **Verify rate sources** - DEFAULT_RATES are hardcoded, consider external API integration
2. **Use Decimal everywhere** - never mix `float` with currency calculations
3. **Check for missing currencies** - if currency not in rates, conversion silently defaults to 1.0
4. **Quantize results** - always `.quantize(Decimal("0.01"))` for display

### When Adding New Security Features

1. Use bcrypt for passwords/PINs (via passlib)
2. Use HS256 for JWT signing (symmetric, fast)
3. Always check token type (access vs. refresh)
4. Raise `HTTPException(401)` for auth failures
5. Test with expired tokens and invalid signatures

### When Adding Currency Support

1. Add new currency to DEFAULT_RATES
2. Define rate as KRW equivalent: `"NEW": Decimal("X.X")`
3. Test conversion both directions
4. Document rate source and update frequency
5. Consider decimal precision in conversions

---

## Related Documentation

- **Parent:** [../AGENTS.md](../AGENTS.md) - FastAPI Backend Application
- **Services:** [../services/AGENTS.md](../services/AGENTS.md) - Business logic using these utilities
- **API Routes:** [../api/AGENTS.md](../api/AGENTS.md) - Endpoints using authentication

---

**Last Updated:** 2026-02-05
**Maintained By:** Development Team
**Python Version:** 3.10+
**Key Dependencies:** python-jose, passlib, fastapi, pydantic
