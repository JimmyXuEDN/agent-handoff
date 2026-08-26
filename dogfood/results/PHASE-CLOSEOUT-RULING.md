# Governance Ruling — Phase Closeout (2026-08-26)

- **Ruled by:** Repository owner (human)
- **Recorded:** 2026-08-26, transcribed by agent verbatim in substance
- **Supersedes:** nothing; extends `CASE06-L3-GATE-RECORD.md` and
  `CASE07-EXPC-RULING.md` (both remain in force)
- **Status:** IMMUTABLE governance record — append-only

## Rulings

### ① Experiment C: PASS — stop model expansion

deepseek-chat and deepseek-v4-flash both show no systematic raw/handoff
difference under counterbalanced verification. Running v4-pro has low marginal
value unless the explicit goal becomes proving cross-model-family generality.
Current evidence sufficiently supports:

> 当前两个 downstream model 未观察到 handoff 质量损失

(No handoff quality loss observed on either downstream model tested.)

### ② L3 = PARTIAL BY DESIGN — do not backfill the human-only gate

Since the owner declines to carry recurring human-scoring cost, and surrogate
judgment must never masquerade as human evidence, the formal status is:

> **L3 = PARTIAL BY DESIGN**

Stop treating it as something to be patched into CLOSED.

### ③ Methodology closeout instead of matrix expansion

Produce a short `CASE06-07-CROSS-MODEL-EXPERIMENT-SUMMARY` covering: hypothesis,
verified variables, B/C results, counterbalance effectiveness, what may and may
not be claimed, why L3 stays PARTIAL, the in-run-judge hallucination methodological
issue, and whether it needs separate handling.

**Do not expand the experiment matrix further.** Close out Experiment B/C and
transition to phase-level governance.

### ④ One-sentence stage conclusion (approved wording)

> 在 Case 06/07 的 counterbalanced 实验中，handoff 相对于 raw 尚未观察到
> 可重复的质量损失；这一结果已在两个 downstream model 上复现，但当前证据
> 仍属于 exploratory / surrogate evidence，不能宣称 L3 human-only validation
> 已完成。

### ⑤ Commit boundary reaffirmed

Infrastructure commits remain strictly separated from experiment artifacts.
Single-file governance-record commits (pattern of `5d14a63`) are correct.
B/C raw runs, blind materials, and surrogate scores stay out of infrastructure
commits for now.
