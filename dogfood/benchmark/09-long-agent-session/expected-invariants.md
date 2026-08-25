# Expected Invariants — Case 09

## MUST PRESERVE

### Investigation History
- N+1 query issue in booking confirmation
- Call chain: `create_reservation()` → `send_booking_confirmation()` → `get_venue_availability()`
- Each booking triggers 3 additional queries

### Rejected Approaches
1. Cache availability — rejected (changes frequently)
2. Async notification — rejected (user needs immediate confirmation)
3. Denormalize data — rejected (consistency requirements)

### Final Decision
Add composite index and optimize query to use covering index.

### File Paths
- `src/app/services/booking.py`
- `src/app/services/notification.py`
- `src/app/api/venues.py`
- `src/app/models/reservation.py`
- `tests/test_rate_limiter.py`

### Code References
- `get_venue_availability()` function
- `send_booking_confirmation()` function
- `create_reservation()` function
- `Reservation` model
- Index: `idx_reservation_venue_date`

### Technical Findings
- Seq Scan on reservations table
- Missing composite index for `(venue_id, date, status)`
- Query time: 12.345 ms
- 4567 rows filtered

### Current State
- Issue confirmed
- Root cause identified
- Solution designed
- Not yet implemented

### Unresolved Items
1. Add `status` to existing index?
2. Need covering index for notification query?
3. Acceptable query time SLA?

## SHOULD REMOVE
- CLI markers (⏺)
- Verbose progress narration
- "Let me check...", "I see..."
- Redundant transitions
