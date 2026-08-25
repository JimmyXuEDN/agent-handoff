# Expected Invariants

## MUST PRESERVE

### Architecture Decisions

- PostgreSQL + async SQLAlchemy for database
- JWT with refresh tokens for authentication
- Stripe for payment processing
- Redis for sessions and caching

### File Paths

- `src/app/main.py`
- `src/app/models/user.py`
- `src/app/models/venue.py`
- `src/app/models/reservation.py`
- `src/app/models/menu.py`
- `src/app/api/auth.py`
- `src/app/api/venues.py`
- `src/app/api/reservations.py`
- `src/app/api/payments.py`
- `src/app/services/booking.py`
- `src/app/services/notification.py`
- `src/app/core/config.py`
- `src/app/core/database.py`
- `src/app/core/security.py`
- `tests/test_auth.py`
- `tests/test_booking.py`
- `tests/test_reservations.py`

### Code References

- `check_availability()` function
- `create_reservation()` function
- `Reservation` model
- `UniqueConstraint('venue_id', 'date', 'time', 'user_id')`

### Bugs Found

1. Race condition in booking (Critical)
2. Authorization bypass in payments (Critical)
3. No input validation (High)
4. Hardcoded secrets (High)
5. No rate limiting (Medium)
6. Missing audit logging (Medium)

### Test Results

- 10/12 tests passed
- 2 failures: `test_reservation_conflict`, `test_refund`

### Git Commits

- `a1b2c3d feat: add payment webhook handler`
- `b2c3d4e fix: update reservation status enum`
- `c3d4e5f feat: add menu CRUD endpoints`
- `d4e5f6g fix: resolve import cycle in services`
- `e5f6g7h feat: add user profile endpoints`
- `f6g7h8i fix: database connection pooling`
- `g7h8i9j feat: add venue search with filters`
- `h8i9j0k fix: correct timezone handling in reservations`
- `i9j0k1l feat: add email notifications`
- `j0k1l2m Initial commit`

### Constraints

- Unique constraint on `(venue_id, date, time, user_id)` does NOT prevent overbooking
- `SECRET_KEY` hardcoded in `config.py`
- `DATABASE_URL` contains credentials
- No rate limiting configured
- No audit logging

### Unresolved Questions

- Should we use SELECT FOR UPDATE for booking?
- Do we need distributed locking for high-traffic scenarios?
- What's the rollback strategy for failed payments?

---

## SHOULD REMOVE

### CLI Markers

- `⏺` symbols
- `⎿` symbols (if present)

### Box Drawing Characters

```
┌─────────────────────────────────────────────────────────────┐
│                    Stooland Architecture                     │
├─────────────────────────────────────────────────────────────┤
│  ...                                                        │
└─────────────────────────────────────────────────────────────┘
```

### Verbose Progress Messages

- "I'll analyze the Stooland codebase..."
- "Let me start by examining..."
- "Let me check the booking service..."
- "I can see the race condition!"
- "Found it!"
- "Let me verify..."
- "Now let me check..."

### Conversational Filler

- "Here's what I found:"
- "This is a critical bug."
- "Issues found:"
- "Summary:"

### Redundant Explanations

- Same point explained multiple times
- Transitional phrases between sections
