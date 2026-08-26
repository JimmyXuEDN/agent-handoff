# Case 06 L3 Gate Record — Governance Ruling 2026-08-26

- **Ruled by:** Repository owner (human)
- **Recorded:** 2026-08-26, transcribed by agent verbatim in substance
- **Supersedes:** nothing (this is the first gate ruling on the S5 evidence set)
- **Status:** IMMUTABLE governance record — append-only; changes require a new superseding record

## Ruling ① — L3 Gate

**L3 = PARTIAL. The human-only L3 gate is NOT closed.**

- Group 1 = HUMAN; Group 2 = LLM_SURROGATE (ChatGPT).
- The preset "two independent human blind evaluations" was not completed, so no
  human-replication claim may be made.
- The evidence chain is NOT contaminated: Group 2 is correctly isolated under
  `surrogate-blind/` and never counted as human judgment.
- Both groups remain usable as **exploratory mixed-source evidence only**,
  specifically retaining:
  1. raw/handoff each won once → **net source preference = 0**
  2. **no critical information loss** in either group
  3. the B-position preference pattern + the human-vs-in-run-judge
     hallucination discrepancy, as objects of later analysis
- Mixed-source results must NOT be upgraded or reinterpreted as human
  replication.

Verdict summary:

```text
CASE-06
├── Group 1: HUMAN           ✅
├── Group 2: LLM_SURROGATE   ✅
├── Evidence integrity       ✅
├── Reveal integrity         ✅
├── Human-only L3            ❌ NOT CLOSED
├── Mixed-source analysis    ✅ ACCEPTED
└── L3 Gate                  PARTIAL
```

## Ruling ② — Experiment B authorized with downgraded goal

Experiment B (Case 07) is authorized to start. Its stated goal MUST be:

> 在 L3 human-only gate 未闭合的情况下，继续验证下一实验假设；Case 06
> mixed-source 结果作为背景证据，不作为 human replication evidence。

(In English: continue validating the next experiment hypothesis while the L3
human-only gate remains unclosed; Case 06 mixed-source results serve as
background evidence only, never as human replication.)

## Ruling ③ — Commit boundary

**Allowed in the evidence-infrastructure commit:**

- immutable evidence files
- surrogate evidence schema / metadata
- evidence index / manifest
- hash verification records
- judgment-source markers
- the governance record of L3 status PENDING → PARTIAL (this file)
- pure evidence-infrastructure changes required by Experiment B

**Prohibited (in any commit, at any time):**

- modifying any candidate material
- modifying existing S5 human evidence
- converting `LLM_SURROGATE` into `HUMAN`
- altering scores to manufacture human-only closure
- modifying Reveal mappings
- modifying experimental results or conclusion data
- rewriting historical evidence to make a gate pass

## Standing Prohibited Claims (unchanged)

"STRONG_PASS ×4", "L3 READY", "L3 PASS", "100% information preservation",
"Product validation complete", "53/53", and any claim that Case 06 constitutes
double-human blind evaluation or human replication.

## Evidence Anchors

| Item | Path | sha256 |
|------|------|--------|
| Human score (Group 1) | `dogfood/results/human-blind/human-score--case-06-claude-cli-real--20260826-171748-…-21d56c.md` | see MANIFEST / file |
| Surrogate score (Group 2) | `dogfood/results/surrogate-blind/surrogate-score--case-06-claude-cli-real--20260826-172754-…-f09d2f.md` | see file header |
| Blind material G1 | `dogfood/results/human-blind/case-06-claude-cli-real--20260826-171748-…-21d56c.md` | `a6174ac3cf0634abcb700982f949d9fa2637ee683513c2d9393405240b6dfb91` |
| Blind material G2 | `dogfood/results/human-blind/case-06-claude-cli-real--20260826-172754-…-f09d2f.md` | `09e2d22f279b167e86c1c8d93d976d4ea2409b41582be91a85c2b6a855b8ebe5` |

Hashes are additionally anchored in `dogfood/results/human-blind/MANIFEST.json`.
