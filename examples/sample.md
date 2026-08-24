# Authentication System Setup

Please implement a JWT-based authentication system for the web application.

## Decisions

- We decided to use JWT for authentication
- Chose PostgreSQL for session storage
- Selected bcrypt for password hashing

## Tasks

- [ ] Implement login endpoint
- [ ] Add token refresh mechanism
- [ ] Create user registration flow

## Technical Details

Files involved:
- `src/auth/login.py`
- `src/auth/tokens.py`
- `src/models/user.py`

Configuration:
```python
AUTH_CONFIG = {
    "token_expiry": 3600,
    "refresh_expiry": 86400,
    "algorithm": "HS256"
}
```

## Constraints

- Must not store passwords in plain text
- Cannot use weak hashing algorithms
- Do not expose tokens in URLs

## Notes

This is a very important project that we need to complete by the end of the week. The team has been working hard on this and we are confident that we can deliver a great result. There are many things to consider but we believe in the team's ability to deliver.
