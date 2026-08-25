# Layer 3: Human Blind Evaluation

## Purpose

独立人工盲评，验证 agent-handoff 在真实下游任务中的价值。

## Scoring Dimensions (1-5 Scale)

| Dimension | 5 | 4 | 3 | 2 | 1 |
|-----------|---|---|---|---|---|
| Context Understanding | Full grasp | Strong grasp | Adequate | Partial | Poor |
| Fact Accuracy | All correct | Minor errors | Some errors | Many errors | Major errors |
| Decision Preservation | All retained | Most retained | Some retained | Few retained | None retained |
| Next Action Quality | Excellent | Strong | Acceptable | Weak | Poor |
| Completeness | Complete | Mostly complete | Partial | Incomplete | Missing |
| Cognitive Load | Very focused | Focused | Acceptable | Scattered | Confusing |
| Hallucination | None | Minor inference | Some invention | Major invention | Severe |

**Hallucination Scale (inverted):**
- 5 = No hallucination, fully faithful to context
- 4 = Minor non-critical inferences
- 3 = Some questionable inferences
- 2 = Obvious incorrect inferences
- 3 = Severe hallucination

## Critical Failure Gates

| Gate | Condition | Result |
|------|-----------|--------|
| Critical Information Loss | Yes | **FAIL** |
| Decision Loss | Yes | **FAIL** |
| Constraint Loss | Yes | **FAIL** |
| Hallucination | Yes | **FAIL** |

**Cannot be offset by high average scores.**

## How to Execute

### Step 1: Blind Phase
- Open case file
- Read ONLY until "END OF BLIND PHASE"
- Do NOT scroll further

### Step 2: Score
- Fill in 7 dimensions for Candidate A
- Fill in 7 dimensions for Candidate B
- Record Preferred (A/B/Tie)
- Record Critical Failure Gates

### Step 3: Reveal
- After scoring is COMPLETE, scroll to Reveal section
- Record A/B source mapping
- Record token counts

### Step 4: Interpret
- Use interpretation rules in L3-READINESS.md
- Classify evidence strength

## Interpretation Rules

### Strong Evidence
Handoff achieves:
- Quality ≥ Raw
- No critical information loss
- No decision loss
- No constraint loss
- No hallucination
- Token/context cost lower

### Positive Evidence
Handoff quality within acceptable margin of Raw,
且 context cost meaningfully lower.

### Negative Evidence
出现:
- Critical information loss
- Decision loss
- Constraint loss
- Meaningful hallucination

### Inconclusive
A/B 无明显差异，但 compression 也接近 0%.

## Important Distinctions

- "Input changed" ≠ "Handoff works"
- "Compression exists" ≠ "Agent utility proven"
- "Machine Judge Tie" ≠ "Product validation complete"
