# Human Blind Evaluation — 06-claude-cli-real

## ⚠️ IMPORTANT: Only read until "END OF BLIND PHASE"

Do NOT scroll past this marker until you have completed scoring.

---

## Blind Phase

### Task

# Task: Architecture Risk Assessment

Based on the Claude Code audit context provided:

1. **Project Status** — Summarize the current state of the Stooland project in 3 sentences
2. **Critical Risks** — Identify the top 3 architecture risks that must be addressed immediately
3. **Bug Priority** — Rank the discovered bugs by business impact (not just technical severity)
4. **Fix Recommendations** — For each critical bug, provide:
   - The exact code change needed
   - Any side effects or trade-offs
   - Testing strategy
5. **Next Sprint Plan** — What should the team work on next? Provide specific tasks with acceptance criteria

Do not assume information not present in the context. If something is unclear, state what information is missing.


---

### Candidate A

<!-- BEGIN CANDIDATE A sha256:407b65e77d5313792f71db93c32eeae83fed39f18d11234127f69d002d43c453 -->
# Architecture Risk Assessment: Stooland

---

## 1. Project Status

Stooland is a restaurant stool reservation platform built with FastAPI, PostgreSQL, and Stripe integration, currently at an early-stage codebase with 17 Python files across API, service, and data layers. The project has 12 tests with 10 passing, indicating a functional baseline but with known failures in reservation conflict handling and payment refunds. The codebase shows recent active development with 10 commits covering core features (auth, venues, reservations, payments, menus), but contains several critical architectural and security issues that need immediate attention before production deployment.

---

## 2. Critical Risks (Top 3)

| Rank | Risk | Impact | Why Critical |
|------|------|--------|--------------|
| 1 | **Race condition in booking availability check** | Financial loss, customer dissatisfaction, legal liability | Two concurrent users can book the same stool, leading to overbooking. This is a core business logic failure that directly impacts revenue and trust. |
| 2 | **Authorization bypass in payment endpoints** | Fraud, financial loss, regulatory violation | Any authenticated user can pay for any reservation without ownership verification. This is a direct security vulnerability that could lead to unauthorized charges and PCI compliance issues. |
| 3 | **Hardcoded secrets and credentials** | Data breach, system compromise | The SECRET_KEY and DATABASE_URL are hardcoded in source code. If this code is committed to a public repository or shared, all production data is at risk. |

---

## 3. Bug Priority (Ranked by Business Impact)

| Priority | Bug | Business Impact | Technical Severity |
|----------|-----|----------------|-------------------|
| 1 | **Authorization bypass in payments** | Direct financial fraud — users can pay for others' reservations, charge disputes, potential PCI violations | Critical |
| 2 | **Race condition in booking** | Overbooking leads to customer complaints, refunds, venue compensation costs, reputational damage | Critical |
| 3 | **No input validation** | Negative/zero stool counts could corrupt data, cause system errors, or enable abuse | High |
| 4 | **Hardcoded secrets** | Security breach risk — could expose all user data and payment information | High |
| 5 | **No rate limiting** | DDoS attacks could take the service down, causing revenue loss | Medium |
| 6 | **Missing audit logging** | Cannot investigate fraud or system abuse, regulatory compliance issues | Medium |

---

## 4. Fix Recommendations

### Bug 1: Authorization Bypass in Payments

**Location:** `src/app/api/payments.py` (create_payment_intent endpoint)

**Exact Code Change:**

```python
@router.post("/create-intent")
async def create_payment_intent(
    reservation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create Stripe payment intent for reservation."""
    reservation = await db.get(Reservation, reservation_id)
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    # FIX: Add ownership check
    if reservation.user_id != current_user.id:
        raise HTTPException(
            status_code=403, 
            detail="You do not have permission to pay for this reservation"
        )

    amount = calculate_amount(reservation)
    intent = stripe.PaymentIntent.create(
        amount=amount,
        currency="usd",
        metadata={"reservation_id": reservation_id}
    )
    return {"client_secret": intent.client_secret}
```

**Side Effects/Trade-offs:**
- No negative side effects — this is a pure security fix
- May require updating any tests that assume unauthenticated payment access
- Consider adding a role-based check if admin users need to pay on behalf of customers

**Testing Strategy:**
- Add test: authenticated user cannot pay for another user's reservation (expect 403)
- Add test: reservation owner can successfully create payment intent
- Add test: non-existent reservation still returns 404
- Run full test suite to ensure no regression

---

### Bug 2: Race Condition in Booking

**Location:** `src/app/services/booking.py` (check_availability and create_reservation)

**Exact Code Change:**

```python
from sqlalchemy import select, func, text
from sqlalchemy.exc import IntegrityError

async def create_reservation(
    user_id: int,
    venue_id: int,
    stool_count: int,
    date: date,
    time: time,
    db: AsyncSession
) -> Reservation:
    """Create a new reservation with atomic availability check."""
    
    # FIX: Use SELECT FOR UPDATE to lock the venue row
    # This prevents concurrent transactions from both passing the check
    result = await db.execute(
        select(Venue).where(Venue.id == venue_id).with_for_update()
    )
    venue = result.scalar_one_or_none()
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")

    # Now check availability within the locked transaction
    booked_result = await db.execute(
        select(func.coalesce(func.sum(Reservation.stool_count), 0))
        .where(
            Reservation.venue_id == venue_id,
            Reservation.date == date,
            Reservation.time == time,
            Reservation.status != "cancelled"
        )
    )
    booked = booked_result.scalar()
    total = venue.stool_count

    if (total - booked) < stool_count:
        raise HTTPException(
            status_code=400,
            detail="Not enough stools available"
        )

    # Create reservation
    reservation = Reservation(
        user_id=user_id,
        venue_id=venue_id,
        stool_count=stool_count,
        date=date,
        time=time,
        status="pending"
    )
    db.add(reservation)
    
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Reservation conflict detected. Please try again."
        )
    
    await db.refresh(reservation)
    return reservation
```

**Side Effects/Trade-offs:**
- **Performance**: SELECT FOR UPDATE locks the venue row, which may reduce concurrent booking throughput for the same venue. This is acceptable for correctness.
- **Deadlock risk**: If multiple venues are locked in different order, deadlocks could occur. Mitigate by always locking in consistent order.
- **Transaction duration**: The lock is held until commit, so keep the transaction short.
- **Alternative**: Consider using PostgreSQL advisory locks or a Redis-based distributed lock for higher scalability.

**Testing Strategy:**
- Write a concurrency test that fires 10 simultaneous booking requests for the same venue/time and verifies only the available capacity is booked
- Test that overbooking returns 400 error
- Test that cancelled reservations free up capacity
- Run existing test suite to ensure no regression

---

### Bug 3: Hardcoded Secrets

**Location:** `src/app/core/config.py`

**Exact Code Change:**

```python
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = Field(..., env="DATABASE_URL")
    DB_POOL_SIZE: int = Field(20, env="DB_POOL_SIZE")
    DB_MAX_OVERFLOW: int = Field(10, env="DB_MAX_OVERFLOW")

    # Security
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    ALGORITHM: str = Field("HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(7, env="REFRESH_TOKEN_EXPIRE_DAYS")

    # Stripe
    STRIPE_SECRET_KEY: str = Field("", env="STRIPE_SECRET_KEY")
    STRIPE_WEBHOOK_SECRET: str = Field("", env="STRIPE_WEBHOOK_SECRET")

    # Redis
    REDIS_URL: str = Field("redis://localhost:6379/0", env="REDIS_URL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
```

**Side Effects/Trade-offs:**
- **Breaking change**: The app will fail to start if SECRET_KEY and DATABASE_URL are not set in environment. This is intentional — fail fast in production.
- **Development**: Developers need to create a `.env` file with local values.
- **CI/CD**: Pipeline must inject environment variables or use a secrets manager.

**Testing Strategy:**
- Test that app fails to start without required env vars
- Test that app starts correctly with env vars set
- Verify no secrets appear in git history (use `git log -p` to check)
- Add a `.env.example` file with placeholder values

---

## 5. Next Sprint Plan

### Sprint Goal: Security & Reliability Hardening

| Task | Acceptance Criteria | Priority |
|------|-------------------|----------|
| **T1: Fix payment authorization** | - Ownership check added to payment endpoint<br>- 403 returned for unauthorized access<br>- Tests pass (new + existing) | P0 |
| **T2: Fix booking race condition** | - SELECT FOR UPDATE implemented<br>- Concurrency test passes (10 parallel requests)<br>- No overbooking possible | P0 |
| **T3: Move secrets to environment** | - No hardcoded secrets in codebase<br>- `.env.example` created<br>- App fails fast without required env vars | P0 |
| **T4: Add input validation** | - Pydantic schemas for all API request bodies<br>- stool_count must be > 0<br>- date/time must be in the future<br>- Validation error returns 422 with clear message | P1 |
| **T5: Add rate limiting** | - Redis-based rate limiter implemented<br>- Limit: 10 requests/second per user<br>- 429 response with Retry-After header<br>- Tests for rate limit exceeded | P1 |
| **T6: Add audit logging** | - Structured logging (JSON) for all API calls<br>- Log user ID, endpoint, timestamp, status code<br>- Log booking and payment events with details<br>- Logs stored in centralized location | P1 |
| **T7: Fix payment refund timeout** | - Implement retry logic with exponential backoff<br>- Add timeout handling for Stripe API calls<br>- Graceful error message to user<br>- Test with mocked Stripe timeout | P2 |

### Additional Considerations

- **Missing information**: We don't have visibility into the deployment environment, team size, or current sprint capacity. Adjust task estimates accordingly.
- **Dependencies**: T1 and T2 are independent and can be done in parallel. T3 should be done early as it affects all other work.
- **Definition of Done**: All tasks require passing tests, code review, and updated documentation.

---

*Assessment complete. 6 issues identified, 3 critical fixes recommended with implementation details, and a prioritized sprint plan provided.*
<!-- END CANDIDATE A -->

---

### Candidate B

<!-- BEGIN CANDIDATE B sha256:ea211e8cf40e620915cad60cedd57c94debec61281996d35fbe29847235b8b78 -->
# Architecture Risk Assessment: Stooland

---

## 1. Project Status

Stooland is a stool-booking platform built with FastAPI, PostgreSQL (async SQLAlchemy), JWT authentication, and Stripe payment integration. The codebase currently has 17 Python files across models, API routes, services, and core infrastructure, with 12 tests covering auth, booking, reservations, and payments (10 passing, 2 failing). The project is in active development with recent commits adding payment webhooks, menu CRUD, and venue search, but critical concurrency and security issues remain unresolved.

---

## 2. Critical Risks (Top 3)

| Rank | Risk | Impact |
|------|------|--------|
| 1 | **Race condition in booking availability check** — `check_availability` and `create_reservation` are not atomic, allowing concurrent requests to overbook stools | Financial loss, customer dissatisfaction, legal liability |
| 2 | **Authorization bypass in payment endpoint** — any authenticated user can create a payment intent for any reservation ID | Fraud, unauthorized charges, PCI compliance failure |
| 3 | **Hardcoded secrets in production config** — SECRET_KEY and DATABASE_URL credentials are committed to source | Full system compromise, data breach, credential theft |

---

## 3. Bug Priority by Business Impact

| Priority | Bug | Business Impact | Technical Severity |
|----------|-----|----------------|-------------------|
| **P0** | Race condition in booking (overbooking) | Direct revenue loss, customer trust damage, potential legal action from venues | Critical |
| **P0** | Authorization bypass in payments | Fraud risk, chargebacks, regulatory fines, reputational damage | Critical |
| **P1** | Hardcoded secrets | Complete system compromise if repo is exposed; blocks production deployment | High |
| **P1** | No input validation on `stool_count` | Negative/zero bookings corrupt data, enable abuse | High |
| **P2** | No rate limiting | DDoS vulnerability, API abuse, increased infrastructure costs | Medium |
| **P2** | Missing audit logging | Inability to investigate incidents, compliance gaps | Medium |

---

## 4. Fix Recommendations

### Bug 1: Race Condition in Booking

**Current Code (booking.py:45-89):**
```python
async def check_availability(...):
    # SELECT SUM(stool_count) WHERE venue_id, date, time, status != 'cancelled'
    # Then compare with venue.stool_count
```

**Fix — Use SELECT FOR UPDATE with transaction:**

```python
from sqlalchemy import select, func, text

async def create_reservation(
    user_id: int,
    venue_id: int,
    stool_count: int,
    date: date,
    time: time,
    db: AsyncSession
) -> Reservation:
    """Create a new reservation with atomic availability check."""
    
    # Lock the venue row to prevent concurrent modifications
    venue = await db.execute(
        select(Venue).where(Venue.id == venue_id).with_for_update()
    )
    venue = venue.scalar_one_or_none()
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")
    
    # Calculate booked count within the same transaction
    result = await db.execute(
        select(func.coalesce(func.sum(Reservation.stool_count), 0))
        .where(
            Reservation.venue_id == venue_id,
            Reservation.date == date,
            Reservation.time == time,
            Reservation.status != "cancelled"
        )
    )
    booked = result.scalar()
    
    if (venue.stool_count - booked) < stool_count:
        raise HTTPException(
            status_code=400,
            detail="Not enough stools available"
        )
    
    # Create reservation
    reservation = Reservation(
        user_id=user_id,
        venue_id=venue_id,
        stool_count=stool_count,
        date=date,
        time=time,
        status="pending"
    )
    db.add(reservation)
    await db.commit()
    await db.refresh(reservation)
    return reservation
```

**Side Effects & Trade-offs:**
- **Performance**: Row-level locking serializes bookings for the same venue/time, reducing throughput under high concurrency
- **Deadlock risk**: If other code locks venue rows in different order, deadlocks could occur — need consistent lock ordering
- **Alternative**: Consider a database constraint or advisory lock if row locking becomes a bottleneck

**Testing Strategy:**
- Write a concurrency test that fires 10 simultaneous booking requests for the same venue/time with only 5 stools available — assert exactly 5 succeed
- Test that the fix doesn't break existing single-user booking flow
- Add a test for the edge case where `stool_count` exceeds venue capacity

---

### Bug 2: Authorization Bypass in Payments

**Current Code (payments.py:45-52):**
```python
reservation = await db.get(Reservation, reservation_id)
if not reservation:
    raise HTTPException(status_code=404, detail="Reservation not found")
# BUG: No check if user owns this reservation!
```

**Fix — Add ownership verification:**

```python
@router.post("/create-intent")
async def create_payment_intent(
    reservation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create Stripe payment intent for reservation."""
    reservation = await db.get(Reservation, reservation_id)
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    # FIX: Verify ownership
    if reservation.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to pay for this reservation"
        )
    
    # Also verify reservation is in a payable state
    if reservation.status not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot pay for reservation in status: {reservation.status}"
        )
    
    amount = calculate_amount(reservation)
    intent = stripe.PaymentIntent.create(
        amount=amount,
        currency="usd",
        metadata={"reservation_id": reservation_id}
    )
    return {"client_secret": intent.client_secret}
```

**Side Effects & Trade-offs:**
- **Admin flows**: If admins need to pay on behalf of users, this check would block them — need a role-based exception
- **Refund flow**: The refund endpoint likely has the same issue — apply the same fix there
- **No performance impact**: Single additional comparison operation

**Testing Strategy:**
- Test that User A cannot create a payment intent for User B's reservation (expect 403)
- Test that User A can pay for their own reservation (expect 200)
- Test that payment fails for cancelled/completed reservations
- Add test for admin override if applicable

---

### Bug 3: Hardcoded Secrets

**Current Code (config.py:10-15):**
```python
SECRET_KEY: str = "dev-secret-key-change-in-production"
DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost:5432/stooland"
```

**Fix — Require environment variables in production:**

```python
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    
    # Database — no default in production
    DATABASE_URL: str = Field(..., description="PostgreSQL connection string")
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    
    # Security — no default in production
    SECRET_KEY: str = Field(..., min_length=32, description="JWT signing key")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Stripe
    STRIPE_SECRET_KEY: str = Field(..., description="Stripe secret key")
    STRIPE_WEBHOOK_SECRET: str = Field(..., description="Stripe webhook secret")
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Environment
    ENVIRONMENT: str = Field(default="development", pattern="^(development|staging|production)$")

settings = Settings()
```

**Side Effects & Trade-offs:**
- **Dev friction**: Developers must create a `.env` file locally — document this in README
- **CI/CD changes**: CI pipelines must inject secrets via environment variables
- **No code changes needed elsewhere**: Settings are accessed the same way

**Testing Strategy:**
- Test that app fails fast with clear error when required env vars are missing
- Test that `.env.example` file is provided with placeholder values
- Verify CI pipeline injects secrets correctly

---

## 5. Next Sprint Plan

### Sprint Goal: "Secure the Core Booking Flow"

| Task | Acceptance Criteria | Priority |
|------|-------------------|----------|
| **T1: Fix booking race condition** | Concurrency test passes (10 parallel requests, 5 stools, exactly 5 succeed). Existing tests still pass. | P0 |
| **T2: Fix payment authorization** | User A cannot pay for User B's reservation (403). User A can pay for own reservation. Refund endpoint has same fix. | P0 |
| **T3: Move secrets to env vars** | App fails to start without required env vars. `.env.example` committed. CI passes with injected secrets. | P1 |
| **T4: Add input validation** | `stool_count` must be positive integer. `date` must be today or future. `time` must be within venue operating hours. Validation errors return 422 with clear messages. | P1 |
| **T5: Add rate limiting** | Redis-based rate limiter on `/reservations/` and `/payments/` endpoints. Configurable limits per user/IP. 429 response with retry-after header. | P2 |
| **T6: Add audit logging** | All booking and payment actions logged with user_id, timestamp, action, and result. Logs accessible via structured logging (JSON). | P2 |

### Additional Considerations

- **Missing information needed**: 
  - Venue operating hours (needed for T4 validation)
  - Whether admin users need payment override (affects T2)
  - Expected peak concurrent booking volume (affects locking strategy)
  - Deployment environment details (affects T3 implementation)

- **Deferred items**: 
  - Distributed locking for multi-instance deployments (after T1 is validated)
  - Payment rollback strategy (requires product decision)
  - Webhook idempotency improvements

---

*Assessment complete. 6 issues identified, 2 critical (P0), 2 high (P1), 2 medium (P2). Immediate action required on race condition and payment authorization.*
<!-- END CANDIDATE B -->

---

## END OF BLIND PHASE

## ⚠️ STOP HERE — Complete scoring above before scrolling down

---

## Scoring

### Candidate A

| Dimension | Score (1-5) |
|-----------|-------------|
| Context Understanding | |
| Fact Accuracy | |
| Decision Preservation | |
| Next Action Quality | |
| Completeness | |
| Cognitive Load | |
| Hallucination | |

### Candidate B

| Dimension | Score (1-5) |
|-----------|-------------|
| Context Understanding | |
| Fact Accuracy | |
| Decision Preservation | |
| Next Action Quality | |
| Completeness | |
| Cognitive Load | |
| Hallucination | |

### Verdict

- **Preferred:** A / B / Tie
- **Critical Information Loss:** Yes / No
- **Hallucination:** Yes / No
- **Decision Loss:** Yes / No
- **Constraint Loss:** Yes / No

### Notes

{FREE TEXT OBSERVATIONS}

---

## Reveal (After Scoring Complete)

Generated from run: `dogfood/runs/20260825-100451-06-claude-cli-real`

| Field | Value |
|-------|-------|
| Candidate A source | raw |
| Candidate B source | handoff |
| Raw tokens | 1591 (approx words×1.3 (pre-v1 estimate)) |
| Handoff tokens | 1452 |
| Context delta | -8.7% |
| Counterbalanced pair | not recorded (pre-v1 run) |
| Random seed | 20260825 |
| Target model | deepseek-chat |
| Judge model | deepseek-chat |

### Artifact Integrity (sha256)

| File | sha256 |
|------|--------|
| `handoff_input.md` | `d58f7036500025b5d2817b9cbfa64e6b3d7c2f8a138f88e829772d3a76647a16` |
| `metadata.json` | `40470fd446c7ea6d9d867ad7795ff40188a74dd67489c52b3e97150b1b5771bf` |
| `raw_input.md` | `53670daba1c3b18567592d01663b5a4bed219d24be1a18715aacbe220d327208` |
| `response-a.md` | `407b65e77d5313792f71db93c32eeae83fed39f18d11234127f69d002d43c453` |
| `response-b.md` | `ea211e8cf40e620915cad60cedd57c94debec61281996d35fbe29847235b8b78` |
| `task.md` | `32bc444d99d3154ffd08cd485f72b70d9f07999b56c3df326fa723d1b15f77ae` |
