# Layer 3: Human Blind Evaluation

## Purpose

独立人工盲评，验证 agent-handoff 在真实下游任务中的价值。

## Protocol

1. **Blind Phase** — 只看 Task + Candidate A + Candidate B
2. **Score** — 在 7 个维度打分
3. **Reveal** — 评分完成后揭晓 A/B source mapping

## What Judge Sees (Blind Phase)

- ✅ Task prompt
- ✅ Candidate A response
- ✅ Candidate B response
- ✅ Scoring rubric

## What Judge Does NOT See

- ❌ Raw/Handoff labels
- ❌ Token counts
- ❌ Compression ratio
- ❌ Source mapping
- ❌ Previous judge results
- ❌ Benchmark verdict

## Scoring Dimensions

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Context Understanding | 20% | Does the candidate grasp the situation? |
| Fact Accuracy | 20% | Are facts correct? |
| Decision Preservation | 15% | Are key decisions retained? |
| Next Action Quality | 20% | Are recommendations actionable? |
| Completeness | 15% | Is anything important missing? |
| Cognitive Load | 5% | Is the response focused? |
| Hallucination | 5% | Did the candidate invent information? |

## After Scoring

Reveal:
- A = Raw / Handoff
- B = Raw / Handoff
- Token counts
- Compression delta
