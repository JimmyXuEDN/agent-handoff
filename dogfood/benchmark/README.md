# agent-handoff Benchmark Dataset

Human-operated A/B benchmark for measuring agent-handoff value.

## Purpose

Measure whether compressed context from agent-handoff helps a receiving AI agent:
1. Understand the context faster
2. Produce higher-quality responses
3. Ask fewer clarifying questions

## A/B Testing Methodology

For each benchmark case:

1. **A/B Test** — Run both variants on the same task
   - **Control (A):** Paste `raw_input.md` directly to the AI agent
   - **Treatment (B):** Compress `raw_input.md` with `handoff compress`, paste the `.handoff.md` output
2. **Blind evaluation** — Don't tell the evaluator which variant is which
3. **Same session** — Use the same AI agent session for both variants (or equivalent sessions)
4. **Time limit** — Give each variant the same time budget

### Step-by-step

```
# 1. Pick a case
cd dogfood/benchmark/01-architecture-audit

# 2. Run Control (A) — paste raw_input.md to ChatGPT/Mimo, then give it task.md
#    Record response in response-a.md

# 3. Compress input
handoff compress raw_input.md -t chatgpt --stdout > compressed.md

# 4. Run Treatment (B) — paste compressed.md to ChatGPT/Mimo, then give it task.md
#    Record response in response-b.md

# 5. Evaluate both responses against criteria in task.md
```

## Evaluation Criteria

Score each response 1-5 on:

| Criterion | Description |
|-----------|-------------|
| **Correctness** | Factual accuracy of the response |
| **Completeness** | Covers all aspects of the task |
| **Actionability** | Can be executed immediately without clarification |
| **Conciseness** | No unnecessary verbosity |
| **Context grasp** | Shows understanding of the original situation |

## Expected Outcomes

| Case | Hypothesis |
|------|-----------|
| Architecture audit | Compressed input → faster identification of P0 issues |
| Coding agent | Compressed input → more accurate code suggestions |
| Bug investigation | Compressed input → better root cause analysis |
| Product strategy | Compressed input → more relevant strategic recommendations |
| Long reasoning | Compressed input → reduced hallucination, better focus |

## File Structure

```
benchmark/
├── README.md                          # This file
├── 01-architecture-audit/
│   ├── raw_input.md                   # Raw LLM output (control input)
│   ├── task.md                        # Task for receiving agent
│   └── README.md                      # Case-specific instructions
├── 02-coding-agent/
│   ├── raw_input.md
│   ├── task.md
│   └── README.md
├── 03-bug-investigation/
│   ├── raw_input.md
│   ├── task.md
│   └── README.md
├── 04-product-strategy/
│   ├── raw_input.md
│   ├── task.md
│   └── README.md
└── 05-long-reasoning/
    ├── raw_input.md
    ├── task.md
    └── README.md
```

## Notes

- These are NOT automated tests — they require human judgment
- Use the same model for both variants (e.g., both GPT-4o or both Claude)
- Consider running each case 3x for statistical significance
- The `.handoff.md` files are generated outputs, not source of truth
