# agent-handoff v0.1 Baseline

Synthetic benchmark baseline reports.

## Purpose

Establish baseline metrics for information preservation before A/B testing.

## Cases

| Case | Type | Status |
|------|------|--------|
| 01-architecture-audit | Code review | ✅ PASS |
| 04-product-strategy | Business strategy | ✅ PASS |
| 05-long-reasoning | Executive summary | ✅ PASS |

## Reports

- `summary.md` — Aggregate metrics
- `case-*.md` — Individual case reports

## How to Regenerate

```bash
# Compress each case
handoff compress dogfood/benchmark/01-architecture-audit/raw_input.md -t chatgpt --stdout > /tmp/case01-handoff.md
handoff compress dogfood/benchmark/04-product-strategy/raw_input.md -t chatgpt --stdout > /tmp/case04-handoff.md
handoff compress dogfood/benchmark/05-long-reasoning/raw_input.md -t chatgpt --stdout > /tmp/case05-handoff.md

# Evaluate each case
handoff evaluate --raw dogfood/benchmark/01-architecture-audit/raw_input.md --handoff /tmp/case01-handoff.md --case "01-architecture-audit" --output dogfood/baseline/case-01-architecture-audit.md
handoff evaluate --raw dogfood/benchmark/04-product-strategy/raw_input.md --handoff /tmp/case04-handoff.md --case "04-product-strategy" --output dogfood/baseline/case-04-product-strategy.md
handoff evaluate --raw dogfood/benchmark/05-long-reasoning/raw_input.md --handoff /tmp/case05-handoff.md --case "05-long-reasoning" --output dogfood/baseline/case-05-long-reasoning.md
```

## What This Measures

**Structural Preservation** — Are extracted entities (facts, decisions, code refs) retained?

**What This Does NOT Measure:**
- Agent handoff quality (requires A/B testing)
- Semantic understanding
- Decision strength preservation
- Hallucination risk
