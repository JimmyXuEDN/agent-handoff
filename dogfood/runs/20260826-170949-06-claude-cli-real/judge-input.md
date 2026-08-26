# Task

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

# Candidate A Response

# Architecture Risk Assessment: Stooland

---

## 1. Project Status

Stooland is a functional restaurant stool booking platform with a FastAPI backend, PostgreSQL database, JWT authentication, and Stripe payment integration. The codebase currently has 17 Python files with 12 tests, of which 10 pass and 2 fail (one due to a confirmed race condition bug, one due to a Stripe API timeout that appears to be an environment issue). The system has core features implemented including user auth, venue management, reservations, and payments, but lacks critical production hardening such as input validation, rate limiting, and proper secret management.

---

## 2. Critical Risks (Top 3)

| Rank | Risk | Impact |
|------|------|--------|
| 1 | **Race condition in booking availability check** | Double-booking of stools leading to venue overcapacity, customer dissatisfaction, and potential legal/commercial liability |
| 2 | **Authorization bypass in payment endpoint** | Any authenticated user can pay for any reservation, enabling payment fraud, data exposure, and potential financial loss |
| 3 | **Hardcoded secrets in production config** | If deployed as-is, the JWT secret key and database credentials are publicly known, allowing full system compromise |

---

## 3. Bug Priority by Business Impact

| Priority | Bug | Business Impact | Technical Severity |
|----------|-----|-----------------|-------------------|
| **P0** | Race condition in booking | Direct revenue loss from overbooked venues; customer trust damage; potential refunds/compensation | Critical |
| **P0** | Authorization bypass in payments | Financial fraud; unauthorized access to payment data; PCI compliance violations | Critical |
| **P1** | Hardcoded secrets | Full system compromise if deployed; data breach; regulatory fines | High |
| **P1** | No input validation | Malicious requests (negative stool counts, oversized values) causing data corruption or DoS | High |
| **P2** | No rate limiting | DDoS vulnerability; API abuse; increased infrastructure costs | Medium |
| **P2** | Missing audit logging | Inability to investigate incidents; compliance failures | Medium |

---

## 4. Fix Recommendations

### Bug 1: Race Condition in Booking

**Location:** `src/app/services/booking.py` (lines 45-89)

**Root Cause:** The `check_availability` and `create_reservation` operations are not atomic. Two concurrent requests can both pass the availability check before either commits.

**Fix — Use SELECT FOR UPDATE with transaction:**

```python
# src/app/services/booking.py

from sqlalchemy import select, func, update
from sqlalchemy.orm import selectinload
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
    
    # Validate input
    if stool_count <= 0:
        raise HTTPException(status_code=400, detail="Stool count must be positive")
    
    # Begin transaction with row-level lock on venue
    async with db.begin():
        # Lock the venue row to prevent concurrent modifications
        venue = await db.execute(
            select(Venue).where(Venue.id == venue_id).with_for_update()
        )
        venue = venue.scalar_one_or_none()
        if not venue:
            raise HTTPException(status_code=404, detail="Venue not found")
        
        # Calculate booked count within the locked transaction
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
        
        # Check availability
        if (venue.stool_count - booked) < stool_count:
            raise HTTPException(
                status_code=400,
                detail=f"Only {venue.stool_count - booked} stools available"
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
    
    # Commit happens when context manager exits
    await db.refresh(reservation)
    return reservation
```

**Side Effects & Trade-offs:**
- **Performance:** Row-level locking on the venue table may reduce concurrent booking throughput for the same venue. This is acceptable given the criticality of data integrity.
- **Deadlock risk:** Low, as we only lock one row per transaction. Ensure all booking operations follow the same lock ordering.
- **Removed `check_availability` as separate function:** The availability check is now embedded in the atomic operation. If you need a read-only check for UI purposes, keep a separate non-locking version.

**Testing Strategy:**
1. **Concurrency test:** Write a test that spawns multiple concurrent booking requests for the same venue/time and asserts that total booked stools never exceed venue capacity.
2. **Unit tests:** Test that negative/zero stool counts are rejected.
3. **Integration test:** Verify that when capacity is reached, subsequent requests return a 400 error.
4. **Load test:** Simulate 100 concurrent bookings for a venue with 50 stools and verify exactly 50 succeed.

---

### Bug 2: Authorization Bypass in Payments

**Location:** `src/app/api/payments.py` (lines 45-52)

**Root Cause:** The payment endpoint does not verify that the authenticated user owns the reservation being paid for.

**Fix — Add ownership check:**

```python
# src/app/api/payments.py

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
            detail=f"Cannot pay for reservation in '{reservation.status}' status"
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
- **No negative side effects:** This is a pure security fix.
- **Additional check:** We also added a status check to prevent paying for cancelled/completed reservations, which is a bonus improvement.

**Testing Strategy:**
1. **Unit test:** Create a reservation for user A, attempt payment as user B, assert 403 response.
2. **Unit test:** Attempt payment for a cancelled reservation, assert 400 response.
3. **Integration test:** Verify that the legitimate owner can still complete payment successfully.
4. **Security test:** Attempt to access payment endpoint without authentication, assert 401.

---

### Bug 3: Hardcoded Secrets

**Location:** `src/app/core/config.py` (lines 10-15)

**Root Cause:** Default values for `SECRET_KEY` and `DATABASE_URL` contain real credentials that would be used if environment variables are not set.

**Fix — Remove defaults and fail fast:**

```python
# src/app/core/config.py

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    
    # Database - REQUIRED, no default
    DATABASE_URL: str = Field(..., description="PostgreSQL connection string")
    DB_POOL_SIZE: int = Field(default=20, ge=1, le=100)
    DB_MAX_OVERFLOW: int = Field(default=10, ge=0, le=50)
    
    # Security - REQUIRED, no default
    SECRET_KEY: str = Field(..., min_length=32, description="JWT signing key")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, ge=5, le=1440)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, ge=1, le=30)
    
    # Stripe - REQUIRED for payment features
    STRIPE_SECRET_KEY: str = Field(..., description="Stripe secret key")
    STRIPE_WEBHOOK_SECRET: str = Field(..., description="Stripe webhook secret")
    
    # Redis - optional with default
    REDIS_URL: str = "redis://localhost:6379/0"

settings = Settings()  # Will raise ValidationError if required vars missing
```

**Side Effects & Trade-offs:**
- **Breaking change:** The app will fail to start if environment variables are not set. This is intentional — fail fast in development rather than silently using insecure defaults.
- **Developer experience:** Developers must create a `.env` file. Provide a `.env.example` template.
- **CI/CD impact:** CI pipelines must set environment variables or use a test-specific config.

**Testing Strategy:**
1. **Config test:** Verify that `Settings()` raises an error when required env vars are missing.
2. **Integration test:** Run the app with a test `.env` file and verify it starts correctly.
3. **Security scan:** Add a CI check that fails if any hardcoded secrets are detected in the codebase.

---

## 5. Next Sprint Plan

### Sprint Goal: "Production Hardening — Security & Data Integrity"

---

#### Task 1: Fix Race Condition in Booking (P0)

**Acceptance Criteria:**
- [ ] `create_reservation` uses `SELECT FOR UPDATE` on the venue row
- [ ] Availability check and reservation creation happen in a single transaction
- [ ] Concurrent booking test passes (100 concurrent requests, exactly 50 succeed for 50-stool venue)
- [ ] Negative/zero stool count returns 400 error
- [ ] All existing tests still pass

**Estimated Effort:** 1-2 days

---

#### Task 2: Fix Authorization Bypass in Payments (P0)

**Acceptance Criteria:**
- [ ] Payment endpoint verifies `reservation.user_id == current_user.id`
- [ ] Payment endpoint rejects reservations in cancelled/completed status
- [ ] Tests added for: unauthorized user (403), cancelled reservation (400), legitimate owner (success)
- [ ] All existing tests still pass

**Estimated Effort:** 0.5-1 day

---

#### Task 3: Move Secrets to Environment Variables (P1)

**Acceptance Criteria:**
- [ ] `config.py` has no default values for `SECRET_KEY`, `DATABASE_URL`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`
- [ ] `.env.example` file created with placeholder values
- [ ] App fails fast with clear error message if required env vars missing
- [ ] CI pipeline updated to set test environment variables
- [ ] Documentation updated in README

**Estimated Effort:** 0.5 day

---

#### Task 4: Implement Input Validation (P1)

**Acceptance Criteria:**
- [ ] All API endpoints validate input types and ranges
- [ ] `stool_count` must be positive integer, max 50 (or venue capacity)
- [ ] `date` must be today or future
- [ ] `time` must be within venue operating hours
- [ ] Validation errors return 422 with clear messages
- [ ] Tests added for invalid inputs

**Estimated Effort:** 1-2 days

---

#### Task 5: Add Rate Limiting (P2)

**Acceptance Criteria:**
- [ ] Redis-based rate limiter implemented (e.g., `slowapi` or custom middleware)
- [ ] Booking endpoint: max 10 requests/minute per user
- [ ] Auth endpoints: max 5 login attempts/minute per IP
- [ ] Payment endpoints: max 5 requests/minute per user
- [ ] Rate limit exceeded returns 429 with `Retry-After` header
- [ ] Tests verify rate limiting behavior

**Estimated Effort:** 1-2 days

---

#### Task 6: Add Audit Logging (P2)

**Acceptance Criteria:**
- [ ] Structured logging implemented (JSON format)
- [ ] Log events: user login/logout, reservation created/cancelled, payment initiated/completed, admin actions
- [ ] Logs include: user ID, IP address, timestamp, action, resource ID, outcome
- [ ] Logs are written to stdout (for containerized deployment) and optionally to a log aggregator
- [ ] No sensitive data (passwords, tokens, full card numbers) in logs

**Estimated Effort:** 1 day

---

#### Task 7: Fix Stripe Refund Test (Environment Issue)

**Acceptance Criteria:**
- [ ] Investigate Stripe API timeout in test environment
- [ ] Use Stripe test mode keys in test environment
- [ ] Add mock Stripe client for unit tests (avoid real API calls)
- [ ] `test_refund` passes consistently

**Estimated Effort:** 0.5-1 day

---

### Sprint Summary

| Task | Priority | Effort | Dependencies |
|------|----------|--------|--------------|
| Fix race condition | P0 | 1-2d | None |
| Fix auth bypass | P0 | 0.5-1d | None |
| Move secrets to env | P1 | 0.5d | None |
| Input validation | P1 | 1-2d | None |
| Rate limiting | P2 | 1-2d | Redis setup |
| Audit logging | P2 | 1d | None |
| Fix Stripe test | P2 | 0.5-1d | Stripe test keys |

**Total estimated effort:** 5.5-9.5 days for a single developer

---

## Missing Information

To fully complete the risk assessment, the following information would be helpful:

1. **Deployment status:** Is this system currently in production, staging, or development only?
2. **Expected traffic:** What's the anticipated concurrent user load?
3. **Team size:** How many developers will work on this?
4. **Compliance requirements:** Are there specific regulations (PCI-DSS, GDPR, etc.) that apply?
5. **Venue capacity limits:** Is there a maximum stool count per venue that should be enforced?
6. **Payment flow details:** What happens after payment succeeds — is the reservation automatically confirmed?

---

# Candidate B Response

# Architecture Risk Assessment: Stooland

---

## 1. Project Status

Stooland is a restaurant stool reservation platform built with FastAPI, SQLAlchemy, and PostgreSQL, featuring JWT authentication, Stripe payment integration, and a service-layer architecture separating business logic from API routes. The project has 17 Python files across API, service, model, and test layers, with 10 of 12 tests currently passing. The codebase is in early-stage development with recent commits focused on payment webhooks, menu CRUD, and reservation status handling, but contains critical concurrency and authorization vulnerabilities that must be addressed before production deployment.

---

## 2. Critical Risks (Top 3)

| Rank | Risk | Impact |
|------|------|--------|
| 1 | **Race condition in booking availability check** | Double-booking of stools leading to venue overcapacity, customer dissatisfaction, and potential legal liability |
| 2 | **Authorization bypass in payment endpoints** | Any authenticated user can pay for or manipulate any reservation, enabling fraud and data exposure |
| 3 | **No input validation on reservation parameters** | Negative or zero stool counts, invalid dates/times, and malformed requests can corrupt data or cause unexpected system behavior |

---

## 3. Bug Priority by Business Impact

| Priority | Bug | Business Impact | Technical Severity |
|----------|-----|-----------------|-------------------|
| 1 | **Authorization bypass in payments** | Direct financial fraud risk; users can pay for others' reservations or access payment data | Critical |
| 2 | **Race condition in booking** | Overbooking leads to customer complaints, refunds, and reputational damage | Critical |
| 3 | **No input validation** | Data corruption, poor UX, potential system abuse | High |
| 4 | **Hardcoded secrets** | Security breach if code is exposed; compliance violations | High |
| 5 | **No rate limiting** | DDoS vulnerability, API abuse, increased infrastructure costs | Medium |
| 6 | **Missing audit logging** | Inability to investigate incidents or meet compliance requirements | Medium |

---

## 4. Fix Recommendations

### Bug 1: Authorization Bypass in Payments

**Location:** `src/app/api/payments.py` (create_payment_intent)

**Current Code:**
```python
@router.post("/create-intent")
async def create_payment_intent(
    reservation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    reservation = await db.get(Reservation, reservation_id)
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    # BUG: No ownership check
```

**Fix:**
```python
@router.post("/create-intent")
async def create_payment_intent(
    reservation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    reservation = await db.get(Reservation, reservation_id)
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    # ADD: Ownership check
    if reservation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to pay for this reservation")
```

**Side Effects/Trade-offs:**
- Prevents legitimate admin/staff from paying on behalf of customers (may need role-based exception)
- Requires reservation to be loaded before payment intent creation (minor performance cost)

**Testing Strategy:**
- Add test: user A cannot create payment intent for user B's reservation (expect 403)
- Add test: user A can create payment intent for own reservation (expect 200)
- Add test: non-existent reservation returns 404

---

### Bug 2: Race Condition in Booking

**Location:** `src/app/services/booking.py` (check_availability + create_reservation)

**Current Code:**
```python
async def check_availability(...):
    # Query booked count
    result = await db.execute(...)
    booked = result.scalar()
    venue = await db.get(Venue, venue_id)
    total = venue.stool_count
    return (total - booked) >= stool_count

async def create_reservation(...):
    available = await check_availability(...)
    if not available:
        raise HTTPException(...)
    reservation = Reservation(...)
    db.add(reservation)
    await db.commit()
```

**Fix (using SELECT FOR UPDATE with transaction):**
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

    # Query booked count within the same transaction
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

**Side Effects/Trade-offs:**
- Row-level locking may reduce concurrency for the same venue (acceptable for this use case)
- Requires transaction to span the entire check-and-insert operation
- May need to handle deadlock exceptions with retry logic

**Testing Strategy:**
- Add concurrent test: fire 10 simultaneous booking requests for 5 available stools, expect only 5 succeed
- Add test: verify no overbooking when multiple users book same time slot
- Add test: cancelled reservations free up capacity

---

### Bug 3: No Input Validation

**Location:** `src/app/api/reservations.py` (book_reservation)

**Current Code:**
```python
@router.post("/")
async def book_reservation(
    venue_id: int,
    stool_count: int,
    date: date,
    time: time,
    ...
):
```

**Fix (using Pydantic model):**
```python
from pydantic import BaseModel, Field, validator

class ReservationCreate(BaseModel):
    venue_id: int = Field(..., gt=0)
    stool_count: int = Field(..., gt=0, le=50)  # Max 50 stools per booking
    date: date
    time: time

    @validator('date')
    def date_not_past(cls, v):
        if v < date.today():
            raise ValueError('Date cannot be in the past')
        return v

@router.post("/")
async def book_reservation(
    reservation_data: ReservationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    reservation = await create_reservation(
        user_id=current_user.id,
        venue_id=reservation_data.venue_id,
        stool_count=reservation_data.stool_count,
        date=reservation_data.date,
        time=reservation_data.time,
        db=db
    )
```

**Side Effects/Trade-offs:**
- API contract changes (breaking change for existing clients)
- Need to update API documentation
- Validation errors return 422 instead of 400 (standard FastAPI behavior)

**Testing Strategy:**
- Add tests for: negative stool_count, zero stool_count, past date, missing fields
- Verify error messages are user-friendly
- Test that valid requests still work

---

## 5. Next Sprint Plan

### Sprint Goal: Fix Critical Security and Data Integrity Issues

| Task | Acceptance Criteria | Priority |
|------|-------------------|----------|
| **T1: Fix payment authorization** | - Ownership check added to create_payment_intent<br>- 403 returned for unauthorized access<br>- Tests pass for authorized/unauthorized scenarios | P0 |
| **T2: Fix booking race condition** | - SELECT FOR UPDATE implemented<br>- Concurrent booking test passes (10 requests, 5 stools, only 5 succeed)<br>- No overbooking possible | P0 |
| **T3: Add input validation** | - Pydantic model for reservation creation<br>- Validation for stool_count > 0<br>- Date cannot be in past<br>- All validation tests pass | P0 |
| **T4: Move secrets to environment** | - SECRET_KEY, DATABASE_URL, STRIPE keys read from env vars<br>- .env.example file created<br>- No hardcoded secrets in codebase | P1 |
| **T5: Add rate limiting** | - Redis-based rate limiter on reservation and payment endpoints<br>- Configurable limits (e.g., 10 requests/minute per user)<br>- Tests verify rate limit enforcement | P1 |
| **T6: Add audit logging** | - Log all reservation and payment actions with user ID, timestamp, and result<br>- Logs stored in structured format (JSON)<br>- Test that logs are generated for key operations | P2 |

### Additional Considerations

- **Missing Information:** The context does not specify whether there is an admin role system, what the expected maximum booking size is, or the current deployment environment. These should be clarified before implementing fixes.
- **Rollback Strategy:** For payment failures, define whether reservations should be automatically cancelled or held for a grace period.
- **Monitoring:** After fixes are deployed, add monitoring for booking conflicts and payment authorization failures to detect regressions early.

---

*Assessment complete. 3 critical bugs identified with concrete fixes, testing strategies, and a prioritized sprint plan.*

---

Compare the two candidates and evaluate their ability to complete the task.
Output your evaluation as JSON.