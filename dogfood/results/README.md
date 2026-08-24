# Benchmark Results

A/B/C comparison results for agent-handoff validation.

## Purpose

Prove that compressed context from agent-handoff helps a receiving AI agent perform better than raw context.

## Methodology

For each case, run 3 groups:

| Group | Input | Command |
|-------|-------|---------|
| A | Raw原文 | (paste raw_input.md directly) |
| B | Handoff 默认 | `handoff compress raw_input.md -t chatgpt --stdout` |
| C | Handoff compact | `handoff compress raw_input.md -t chatgpt --compact --stdout` |

First round: skip Group C (test protocol, not extreme compression).

## Execution Order

| Priority | Case | Category | Why First |
|----------|------|----------|-----------|
| 1 | 01-architecture-audit | Code review | Core use case — Claude Code → ChatGPT handoff |
| 2 | 05-long-reasoning | Executive summary | Tests long-context distillation |
| 3 | 04-product-strategy | Business strategy | Tests extreme compression boundary |

**Why not 04 first:**容易产生假阳性。模型可能回答很好，但战略依据已丢失。

## Scoring Dimensions (7 items)

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Context understanding | 20% | Does the AI grasp the situation? |
| Fact accuracy | 20% | Are facts preserved correctly? |
| Decision preservation | 15% | Are decisions retained? |
| Next action quality | 20% | Are recommendations actionable? |
| Completeness | 10% | Is anything important missing? |
| Cognitive load | 5% | Is the response faster/more focused? |
| **Hallucination** | 10% | Did the AI invent missing information? (1=obvious errors, 5=no fabrication) |

## Success Criteria

### Strong Win
- Quality ≥ Raw
- Token ≤ Raw 70%

### Acceptable
- Quality slightly lower (≤10%)
- Token significantly reduced (≥50%)

### Fail
- Lost critical decisions
- Incorrect facts
- Wrong next-step recommendations

## Files

- `template.md` — Blank template for new results
- `case-*.md` — Completed evaluations
