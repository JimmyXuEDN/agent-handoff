# Case 01: Architecture Audit

**Category:** Code review
**Difficulty:** Medium
**Expected time:** 10 minutes

## Scenario

A developer just completed an architecture audit of the agent-handoff project. The audit report contains:
- Project structure
- Architecture decisions
- Known issues (P0-P3)
- Test coverage data

You are the next developer who needs to continue working on this project.

## What to Test

- Can the AI quickly identify the most critical issues?
- Does it understand the project structure from the compressed context?
- Can it provide actionable fix suggestions?

## Scoring Guidance

**5/5** — Immediately identifies P0 issue, provides exact fix, suggests relevant architecture improvement
**3/5** — Identifies issues but fix suggestions are vague or incomplete
**1/5** — Asks clarifying questions about what was already in the input

## Variants

| Variant | Input file | Compression target |
|---------|-----------|-------------------|
| Control A | `raw_input.md` | None (paste raw) |
| Treatment B | `raw_input.md` | `chatgpt` or `claude` |
