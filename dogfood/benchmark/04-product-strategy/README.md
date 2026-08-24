# Case 04: Product Strategy

**Category:** Business strategy & analysis
**Difficulty:** Medium
**Expected time:** 10 minutes

## Scenario

A product manager completed a strategy report for a bar stool booking platform. The report covers market analysis, Phase 1 results, Phase 2 planning, and competitive strategy. You are the CEO reviewing this report.

## What to Test

- Can the AI extract key metrics from compressed business data?
- Does it understand market dynamics and competitive positioning?
- Can it provide actionable strategic recommendations?

## Scoring Guidance

**5/5** — References specific metrics, challenges assumptions with data, provides prioritized resource allocation with reasoning
**3/5** — Provides general strategic advice without referencing specific data points
**1/5** — Asks for clarification on data already in the report

## Variants

| Variant | Input file | Compression target |
|---------|-----------|-------------------|
| Control A | `raw_input.md` | None (paste raw) |
| Treatment B | `raw_input.md` | `chatgpt` or `claude` |
