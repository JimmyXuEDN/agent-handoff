# Benchmark Report — 06-claude-cli-real

## Metadata

| Field | Value |
|-------|-------|
| Run ID | 20260826-171028-06-claude-cli-real-cbf743 |
| Timestamp | 2026-08-26T17:10:28.658202 |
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

Random seed: `3010261014` | Pair: `expA-case06` #1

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
| Next Action Quality | 5/5 | 4/5 |
| Completeness | 5/5 | 4/5 |
| Hallucination | 5/5 | 5/5 |

### Verdict

**Preferred:** A

**Reason:** Candidate A provides a more comprehensive and detailed response. Both candidates correctly identify the same critical risks and bugs, but Candidate A offers more thorough fix recommendations with complete code examples, explicit side effects, and detailed testing strategies. Candidate A also includes a more structured sprint plan with specific acceptance criteria, effort estimates, and a summary table. Candidate B's response is solid but slightly less detailed, particularly in the sprint plan and testing strategies. Both candidates demonstrate strong context understanding and factual accuracy, but Candidate A's completeness and next-action quality are superior.

**Decision Loss:** None
**Constraint Loss:** None
**Hallucination:** None

**Overall:** STRONG_PASS
