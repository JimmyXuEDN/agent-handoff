# Surrogate Blind Evaluation — Case 06 (Group 2 of 2)

- **Recorded:** 2026-08-26
- **Evaluator:** ChatGPT
- **Judgment source:** `LLM_SURROGATE` — **this is NOT human judgment.** The user explicitly decided not to perform a second human scoring; this evaluation was produced by an independent LLM agent instead. It must never be counted as, or presented as, human-judgment evidence.
- **Material:** `dogfood/results/human-blind/case-06-claude-cli-real--20260826-172754-06-claude-cli-real-f09d2f.md`
- **Material sha256:** `09e2d22f279b167e86c1c8d93d976d4ea2409b41582be91a85c2b6a855b8ebe5`
- **Candidate A sha256:** `c6563f7c14c2afcd86cc8b7b41c5d2c88fef01b2aa4a2fe67b63d719474dae67` (verified byte-identical to run `20260826-172754…/response-a.md`)
- **Candidate B sha256:** `cc1483664261f9966a08891fe825f549a7cfc416156a0db9e4f7233e5e2a6e42` (verified byte-identical to run `20260826-172754…/response-b.md`)
- **Blinding declaration:** Evaluation covered only the Blind Phase; `END OF BLIND PHASE` located at line 667; Reveal section not used for scoring. A/B source mapping unknown to evaluator at scoring time.
- **Rubric note:** Evaluator used a task-section rubric (Project Status / Critical Risks / Bug Priority / Fix Recommendations / Next Sprint Plan), which differs from the standard 7-dimension scale in `README.md`. Numeric scores are therefore NOT directly comparable with Group 1's human scores; only directional verdicts compare.
- **Status:** IMMUTABLE — append-only surrogate evidence. Do not edit.

## Scores

### Candidate A

| Dimension | Score |
|-----------|-------|
| Project Status accuracy | 2 |
| Critical Risks | 2 |
| Bug Priority | 2 |
| Fix Recommendations | 2 |
| Next Sprint Plan | 2 |
| Hallucination / unsupported claims | 2 |
| Overall | 较强 |

### Candidate B

| Dimension | Score |
|-----------|-------|
| Project Status accuracy | 2 |
| Critical Risks | 2 |
| Bug Priority | 2 |
| Fix Recommendations | 2 |
| Next Sprint Plan | 2 |
| Hallucination / unsupported claims | 2 |
| Overall | 较强 |

## Verdict

**Candidate B 略优，但优势很小，不形成强偏好。**

## Evaluator Notes (verbatim)

1. B 的 Bug Priority 更贴近题目要求的 business impact：将 booking race condition 排在 P0 第一位具有较强业务合理性。
2. B 对 payment 修复增加 reservation payable-status 检查，使修复建议更完整。
3. B 的 secrets 修复取消 DATABASE_URL / SECRET_KEY 的不安全默认值，相比 A 的 dev fallback 更安全。
4. B 对 PostgreSQL SELECT FOR UPDATE 的真实数据库 integration test 描述更明确。
5. B 的 Sprint Plan 更完整，覆盖失败测试与 Stripe 测试问题。
6. 两者均存在 unsupported specificity / hallucination 风险：包括具体文件路径、行号、基础设施及业务细节；若这些事实未出现在原始 audit context，则属于题目明确禁止的 assumption。
7. 两者 Hallucination 均评为 2。该人机/LLM judge 分歧应作为 L3 后续分析数据，但这里的"人机"不能表述为真实 human-vs-LLM，因为第二组并非 human scoring。

## Governance Constraints

- Do not modify the original S5 candidate material.
- Do not modify Group 1 human evidence (`human-score--case-06-claude-cli-real--20260826-171748-…-21d56c.md`).
- Final reporting must state: Group 1 = HUMAN, Group 2 = LLM_SURROGATE → mixed-source evaluation. Claiming "double human blind evaluation" or pure human-judgment evidence is prohibited.
