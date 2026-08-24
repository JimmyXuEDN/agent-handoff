# agent-handoff v0.1 Synthetic Baseline

> This is v0.1 synthetic baseline.

## Summary

| Case | Raw Size | Handoff Size | Token Delta | Structural Preservation | Verdict |
|------|----------|--------------|-------------|------------------------|---------|
| 01-architecture-audit | 2,526 | 2,640 | -4.5% | 95.7% | PASS |
| 04-product-strategy | 1,714 | 1,841 | -7.4% | 100.0% | PASS |
| 05-long-reasoning | 5,324 | 4,392 | 17.5% | 100.0% | PASS |

## Aggregate

| Metric | Value |
|--------|-------|
| Average Preservation | 98.6% |
| Average Token Delta | 1.9% |
| Cases PASS | 3/3 |

## Key Findings

### 1. Structural Preservation is High

All cases preserve >95% of extracted entities (facts, decisions, code refs).

### 2. Token Delta Varies by Content Type

| Content Type | Token Delta | Explanation |
|-------------|-------------|-------------|
| Code-heavy | -4% to -7% | Code blocks preserved verbatim |
| Text-heavy | +17% | Structure added, noise removed |

### 3. Negative Delta is Expected

Clean documents may show negative compression because:
- Section headers preserved
- Code blocks preserved verbatim
- Structure metadata added

This is correct behavior for v0.1 (preserve, don't summarize).

## Limitations

This baseline measures **structural preservation**, not **agent handoff quality**.

To measure quality, run A/B tests with real LLM responses.

## Next Steps

1. Run A/B tests on Case 01 (architecture audit)
2. Compare raw vs handoff responses
3. Score on 7 dimensions
4. Determine if PASS translates to agent quality improvement
