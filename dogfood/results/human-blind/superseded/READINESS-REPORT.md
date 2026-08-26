# Layer 3 Human Blind Validation Readiness Report

## 1. Run Integrity

| Case | Files Complete | Metadata Valid | A/B Different | Status |
|------|---------------|----------------|---------------|--------|
| 06 | ✅ 11 files | ✅ All fields | ✅ Yes (-8.7%) | READY |
| 07 | ✅ 11 files | ✅ All fields | ✅ Yes (-12.3%) | READY |
| 08 | ✅ 11 files | ✅ All fields | ⚠️ No (0%) | READY* |
| 09 | ✅ 11 files | ✅ All fields | ⚠️ No (0%) | READY* |

*Cases 08/09 raw = handoff, but responses are still different (model generated different outputs from identical input).

## 2. Experimental Validity

| Check | Status |
|-------|--------|
| Source artifact = Claude CLI output | ✅ |
| Target model = DeepSeek | ✅ |
| Temperature = 0 | ✅ |
| Seed = 20260825 | ✅ |
| A/B randomized | ✅ |
| Judge blind (LLM) | ✅ |
| Judge blind (Human) | ✅ Protocol ready |
| No source labels in judge input | ✅ |
| Metadata complete | ✅ |

## 3. Human Blind Protocol

**Judge sees:**
- Task prompt
- Candidate A response
- Candidate B response
- Scoring rubric

**Judge does NOT see:**
- Raw/Handoff labels
- Token counts
- Compression ratio
- Source mapping
- Previous results

**After scoring:**
- Reveal A = Raw/Handoff
- Reveal B = Raw/Handoff
- Reveal token counts

## 4. Required Artifacts

| Artifact | Location | Status |
|----------|----------|--------|
| README.md | `dogfood/results/human-blind/` | ✅ |
| template.md | `dogfood/results/human-blind/` | ✅ |
| case-06.md | `dogfood/results/human-blind/` | ✅ |
| case-07.md | `dogfood/results/human-blind/` | ✅ |
| case-08.md | `dogfood/results/human-blind/` | ✅ |
| case-09.md | `dogfood/results/human-blind/` | ✅ |

## 5. Confounders

### Confounder 1: Same-Model Target/Judge

**问题：** Batch 1 使用 DeepSeek target + DeepSeek judge
**影响：** Judge 可能对同模型输出有偏好
**缓解：** L3 Human Judge 消除此 confounder

### Confounder 2: Cases 08/09 Raw = Handoff

**问题：** 代码密集内容无压缩
**影响：** 无法测试 handoff 在这些场景的价值
**缓解：** 这是预期行为，不是缺陷

### Confounder 3: Tie 可能代表两种含义

**问题：** Tie 可能意味着：
- A. handoff 成功（质量保持）
- B. compressor 无差异（没产生变化）

**区分方法：**
- Cases 06/07: Delta ≠ 0，Tie = handoff 成功
- Cases 08/09: Delta = 0，Tie = 无差异（但 responses 仍不同）

## 6. Current Evidence Strength

| 层级 | 证据 | 强度 |
|------|------|------|
| L1 Structural | 53/53 invariants | STRONG |
| L2 Same-Model | 4/4 Tie, 0 hallucination | MODERATE |
| L3 Human Judge | Pending | — |

## 7. Whether L3 Is Worth Running

**YES.**

理由：
1. 消除 same-model judge confounder
2. 提供人类判断视角
3. 最低成本（无需新 API）
4. 最高价值（人类判断 > LLM judge）

## 8. Exact Commands / Files Needed

### 执行 L3

1. 打开 `dogfood/results/human-blind/case-06-claude-cli-real.md`
2. 只看 "Blind Phase" 部分
3. 阅读 Task + Candidate A + Candidate B
4. 在 Scoring 表格中打分
5. 填写 Verdict
6. 完成后查看 "Reveal" 部分

对 case-07, 08, 09 重复上述步骤。

### 记录结果

在每个 case 文件的 Scoring 表格中填写分数。

---

**L3 Human Blind Validation: READY TO EXECUTE**
