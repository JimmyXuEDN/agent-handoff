# Expected Invariants — Case 08

## MUST PRESERVE

### Changed Files
- `src/app/core/rate_limiter.py` (new)
- `src/app/main.py` (modified)
- `src/app/core/config.py` (modified)
- `tests/test_rate_limiter.py` (new)

### Code References
- `RateLimiterMiddleware` class
- `redis.from_url()` connection
- `_get_client_id()` method
- `X-RateLimit-Remaining` header
- `429` status code
- `Retry-After` header

### Test Results
- 3/3 tests passing
- `test_rate_limit_allows_normal_requests`
- `test_rate_limit_blocks_excessive_requests`
- `test_health_check_skips_rate_limit`

### Git State
- Commit: `a1b2c3d feat: add rate limiting middleware`
- 4 files changed, 89 insertions

### Remaining Issues
1. Redis connection pooling not configured
2. No distributed rate limiting
3. No admin bypass
4. No metrics/alerting

### Constraints
- Rate limit: 60 requests/minute
- Health check exempt from rate limiting
- Client ID based on API key or IP

## SHOULD REMOVE
- CLI markers (⏺)
- Verbose progress narration
- "Let me check...", "Now let me..."
- Redundant transitions
