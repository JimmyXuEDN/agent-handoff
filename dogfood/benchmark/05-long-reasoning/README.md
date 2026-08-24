# Case 05: Long Reasoning Report

**Category:** Executive summary & decision support
**Difficulty:** Medium
**Expected time:** 10 minutes

## Scenario

A technical architect completed a 3000+ word analysis of a microservices migration. The report covers current problems, proposed solution, migration plan, risks, and costs. You are the CEO who needs to make a go/no-go decision.

## What to Test

- Can the AI compress a long technical report into executive-friendly format?
- Does it extract the right metrics for business decisions?
- Can it provide actionable recommendations despite technical complexity?

## Scoring Guidance

**5/5** — Provides clear executive summary, ranks metrics by business impact, gives definitive go/no-go with reasoning, proposes viable alternative
**3/5** — Summarizes correctly but recommendations are vague or missing
**1/5** — Gets lost in technical details, doesn't answer the business question

## Variants

| Variant | Input file | Compression target |
|---------|-----------|-------------------|
| Control A | `raw_input.md` | None (paste raw) |
| Treatment B | `raw_input.md` | `chatgpt` or `claude` |
