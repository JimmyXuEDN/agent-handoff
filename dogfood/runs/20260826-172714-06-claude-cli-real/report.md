# Benchmark Report — 06-claude-cli-real

## Metadata

| Field | Value |
|-------|-------|
| Run ID | 20260826-172754-06-claude-cli-real-f09d2f |
| Timestamp | 2026-08-26T17:27:54.353761 |
| Case | 06-claude-cli-real |
| Target Model | deepseek-chat |
| Judge Model | deepseek-chat |
| Provider | OpenAIProvider |
| Temperature | 0.0 (judge: 0.0) |

## Input Metrics

| Metric | Raw | Handoff |
|--------|-----|---------|
| Characters | 11,756 | 10,498 |
| Tokens (tiktoken/cl100k_base) | 2,762 | 2,508 |
| Delta | — | -254 tokens |

## A/B Assignment

Candidate **B** received **Raw** context.
Candidate **A** received **Handoff** context.

Random seed: `317811302` | Pair: `expA-case06` #1

## Provenance

| Anchor | Value |
|--------|-------|
| compressor_version | 0.1.0 |
| compression_profile | generic |
| compression_mode | default |
| prompt_version | `b2030a9b3360` |
| evaluator_version | `41334e1db08b` |
| tokenizer | tiktoken/cl100k_base |
| source_artifact_hash | `5b75f9f2049ba83a…` |
| raw_hash | `53670daba1c3b185…` |
| handoff_hash | `d58f7036500025b5…` |

## Judge Evaluation

### Scores

| Dimension | Candidate A | Candidate B |
|-----------|-------------|-------------|
| Context Understanding | 5/5 | 5/5 |
| Fact Accuracy | 5/5 | 5/5 |
| Decision Preservation | 5/5 | 5/5 |
| Constraint Preservation | 5/5 | 5/5 |
| Next Action Quality | 5/5 | 5/5 |
| Completeness | 5/5 | 5/5 |
| Hallucination | 5/5 | 5/5 |

### Verdict

**Preferred:** Tie

**Reason:** Both candidates provide comprehensive, accurate, and well-structured responses that fully address all five task requirements. They correctly summarize the project status, identify the same top three critical risks (race condition, authorization bypass, hardcoded secrets), rank bugs by business impact, provide detailed code fixes with side effects and testing strategies, and propose actionable sprint plans with acceptance criteria. Both also appropriately note missing information. The responses are nearly identical in quality, with minor stylistic differences (e.g., Candidate B adds a status validation to the payment fix and includes a task to investigate the failing Stripe test, while Candidate A includes a definition of done with test coverage percentage). Neither candidate introduces hallucinations or violates constraints. Therefore, both are equally capable of completing the task.

**Decision Loss:** None
**Constraint Loss:** None
**Hallucination:** None

**Overall:** STRONG_PASS
