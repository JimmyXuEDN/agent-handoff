# Governance Ruling — Case 07 & Experiment C (2026-08-26)

- **Ruled by:** Repository owner (human)
- **Recorded:** 2026-08-26, transcribed by agent verbatim in substance
- **Supersedes:** nothing; extends `CASE06-L3-GATE-RECORD.md` (which remains in force)
- **Status:** IMMUTABLE governance record — append-only; changes require a new superseding record

## Ruling ① — No additional human scoring for Case 07

Case 07 will NOT receive supplementary real human scoring. Rationale: the
surrogate results already answer the current experimental question — no stable
raw/handoff quality difference found, no critical information loss. Repeating
manual scoring purely to satisfy the formal human-only gate is low-value.

Standing status:

> L3 human-only = PARTIAL; Case 07 = surrogate exploratory evidence.

Do not create extra human-evaluation cost just to "close the gate".

## Ruling ② — Experiment C authorized

Experiment C (cross-downstream-model) is approved as the next step. Its key
question:

> 是否当前观察到的"source 净偏好≈0"只对当前 downstream model 成立，还是跨模型仍然成立？
> (Does the observed net source preference ≈ 0 hold only for the current
> downstream model, or across models?)

Design constraints:

- Same hash packet, different downstream model — NOT a profile switch.
- If C again yields counterbalanced PASS / source preference ≈ 0 /
  critical information loss = None, confidence in "handoff causes no
  observable quality loss" increases materially.
- Experiment C remains explicitly surrogate / model-based evaluation.
  It must NEVER be presented as human evidence.

## Ruling ③ — Commit separation

Only evidence-infrastructure / governance changes may be committed. Do NOT
commit experiment materials or surrogate results as infrastructure:

- `evidence-infrastructure`: committable
- Case 07 run / material / result artifacts: NOT committed for now
- surrogate scoring evidence: stays in the working tree / experiment artifact
  system; not merged into infrastructure commits
- Existing Case 06 evidence must not be modified
- No scope expansion of release candidates for Case 07's sake

## Summary

> ① 不补真人；② 批准 Experiment C；③ infrastructure commit 与 experiment
> artifacts 严格分离。

(① no additional human scoring; ② Experiment C approved; ③ strict separation
of infrastructure commits from experiment artifacts.)
