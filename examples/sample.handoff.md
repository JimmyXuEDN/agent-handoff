## Objective

Please implement a JWT-based authentication system for the web application.

## Context Summary

Authentication System Setup Please implement a JWT-based authentication system for the web application. Decisions

## Key Facts

- Configuration:
- AUTH_CONFIG = {

## Key Decisions

- We decided to use JWT for authentication
- Chose PostgreSQL for session storage
- Selected bcrypt for password hashing

## Technical Details

- src/auth/login.py
- src/auth/tokens.py
- src/models/user.py
```python
AUTH_CONFIG = {
    "token_expiry": 3600,
    "refresh_expiry": 86400,
    "algorithm": "HS256"
}
```

## Open Items

- Implement login endpoint
- Add token refresh mechanism
- Create user registration flow
- Must not store passwords in plain text

## Constraints & Requirements

- Cannot use weak hashing algorithms
- Do not expose tokens in URLs
