# Case 03: Bug Investigation

**Category:** Debugging & root cause analysis
**Difficulty:** Hard
**Expected time:** 15 minutes

## Scenario

A production bug report describes a race condition in a reservation system. Two users can book the same stool simultaneously. Previous fix attempts failed. You are the engineer assigned to investigate and fix.

## What to Test

- Can the AI understand a complex concurrency bug from compressed context?
- Does it correctly identify the race condition window?
- Can it provide a working solution with proper locking?

## Scoring Guidance

**5/5** — Correctly identifies TOCTOU race condition, explains why FOR UPDATE doesn't work, provides SELECT ... FOR UPDATE with proper transaction scope or optimistic locking
**3/5** — Identifies the race condition but solution is incomplete or has edge cases
**1/5** — Misidentifies the root cause or suggests a fix that doesn't address the issue

## Variants

| Variant | Input file | Compression target |
|---------|-----------|-------------------|
| Control A | `raw_input.md` | None (paste raw) |
| Treatment B | `raw_input.md` | `chatgpt` or `claude` |
