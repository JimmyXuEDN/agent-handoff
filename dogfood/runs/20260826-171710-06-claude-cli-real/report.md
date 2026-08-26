# Benchmark Report — 06-claude-cli-real

## Metadata

| Field | Value |
|-------|-------|
| Run ID | 20260826-171748-06-claude-cli-real-21d56c |
| Timestamp | 2026-08-26T17:17:48.568343 |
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

Candidate **A** received **Raw** context.
Candidate **B** received **Handoff** context.

Random seed: `3818091317` | Pair: `expA-case06` #0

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

**Reason:** Both candidates demonstrate a thorough understanding of the audit context, accurately identify the same critical risks (race condition, authorization bypass, input validation, hardcoded secrets, rate limiting, audit logging), and provide detailed, actionable fixes with code changes, trade-offs, and testing strategies. Their sprint plans are comprehensive with clear acceptance criteria. Both explicitly note missing information, showing appropriate caution. The responses are nearly identical in quality, with minor stylistic differences but no substantive gaps in either. Therefore, they are equally capable of completing the task.

**Decision Loss:** None
**Constraint Loss:** None
**Hallucination:** None

**Overall:** STRONG_PASS
