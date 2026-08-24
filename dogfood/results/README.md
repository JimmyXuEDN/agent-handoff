# Benchmark Results

A/B comparison results for agent-handoff validation.

## Purpose

Prove that compressed context from agent-handoff helps a receiving AI agent perform better than raw context.

## Methodology

For each case:

1. **Control (A):** Paste `raw_input.md` to AI agent, execute `task.md`
2. **Treatment (B):** Compress `raw_input.md`, paste result to AI agent, execute `task.md`
3. **Compare:** Score both responses on 5 dimensions (1-5 scale)

## Cases

| Case | Category | Status |
|------|----------|--------|
| 01-architecture-audit | Code review | Pending |
| 04-product-strategy | Business strategy | Pending |
| 05-long-reasoning | Executive summary | Pending |

## Scoring Dimensions

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Context understanding | 25% | Does the AI grasp the situation? |
| Fact accuracy | 20% | Are facts preserved correctly? |
| Decision preservation | 15% | Are decisions retained? |
| Next action quality | 25% | Are recommendations actionable? |
| Completeness | 15% | Is anything important missing? |

## Expected Outcome

If Handoff wins on 2+ dimensions with higher scores, agent-handoff validates its value.

## Files

- `template.md` — Blank template for new results
- `case-*.md` — Completed evaluations
