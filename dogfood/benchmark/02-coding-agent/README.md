# Case 02: Coding Agent

**Category:** Code review & extension
**Difficulty:** Hard
**Expected time:** 15 minutes

## Scenario

A developer implemented JWT authentication for a FastAPI app. The implementation works but has security issues and missing features. You are the security reviewer who needs to approve or reject this code.

## What to Test

- Can the AI identify security vulnerabilities from compressed code?
- Does it understand the implementation well enough to suggest improvements?
- Can it provide working code fixes, not just descriptions?

## Scoring Guidance

**5/5** — Identifies SECRET_KEY hardcoding, missing token refresh, no rate limiting; provides working fix code
**3/5** — Identifies some issues but fix suggestions are incomplete or incorrect
**1/5** — Misses critical security issues or asks what the code does

## Variants

| Variant | Input file | Compression target |
|---------|-----------|-------------------|
| Control A | `raw_input.md` | None (paste raw) |
| Treatment B | `raw_input.md` | `chatgpt` or `claude` |
