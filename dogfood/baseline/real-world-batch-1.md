# Real-world Validation Batch 1

> Date: 2026-08-25
> Target: deepseek-chat
> Judge: deepseek-chat
> Seed: 20260825

## Experiment Matrix

| Case | Type | Raw Tokens | Handoff Tokens | Delta | Compression |
|------|------|-----------|----------------|-------|-------------|
| 06 | Claude CLI Real | 1,591 | 1,452 | -139 | -8.7% |
| 07 | Architecture Analysis | 1,019 | 894 | -125 | -12.3% |
| 08 | Coding Implementation | 854 | 854 | 0 | 0% |
| 09 | Long Agent Session | 952 | 952 | 0 | 0% |

## MUST PRESERVE Preservation

| Case | Invariants | Preserved | Status |
|------|-----------|-----------|--------|
| 06 | 13 | 13 | ✅ 100% |
| 07 | 14 | 14 | ✅ 100% |
| 08 | 14 | 14 | ✅ 100% |
| 09 | 12 | 12 | ✅ 100% |

**Total: 53/53 invariants preserved (100%)**

## Judge Results

| Case | Preferred | Decision Loss | Constraint Loss | Hallucination | Overall |
|------|-----------|---------------|-----------------|---------------|---------|
| 06 | Tie | None | None | None | STRONG_PASS |
| 07 | Tie | None | None | None | STRONG_PASS |
| 08 | Tie | None | None | None | STRONG_PASS |
| 09 | Tie | None | None | None | STRONG_PASS |

**All 4 cases: Tie / STRONG_PASS**

## Compression Distribution

| Category | Cases | Avg Compression |
|----------|-------|-----------------|
| CLI noise present | 06, 07 | -10.5% |
| Code-heavy | 08, 09 | 0% |

## Which Types获得 Compression

- **CLI presentation noise** (box drawing, markers, filler): ✅ -8% to -12%
- **Code blocks**: ❌ 0% (preserved verbatim)
- **Clean markdown**: ❌ 0% (no noise to remove)

## Which Types获 0% or Negative

- **Code implementation** (Case 08): 0% — code blocks preserved
- **Long investigation** (Case 09): 0% — investigation text preserved

## Case 09 +2% Analysis

**不是结构开销问题。**

原因：Case 09 的 raw_input 本身已经高度信息密集（investigation history, code, decisions），没有可删除的 CLI presentation noise。Compressor 保留了所有内容，raw = handoff。

属于 **Category A**: 原始 session 本身已经高度信息密集。

## v0.1 Product Hypothesis Assessment

### Supported

1. ✅ **CLI noise removal works** — Cases 06, 07 show 8-12% reduction
2. ✅ **Information preservation is perfect** — 53/53 invariants preserved
3. ✅ **No hallucination** — Judge confirmed 0 hallucination across all cases
4. ✅ **Downstream quality maintained** — All Tie / STRONG_PASS

### Not Yet Proven

1. ❓ **普遍性** — Only 4 cases tested
2. ❓ **Long session compression** — Case 09 shows 0% for dense content
3. ❓ **Different models** — Only tested with DeepSeek

## v0.2 Candidate Findings

1. **Code-heavy content**: Compressor preserves verbatim, 0% compression — may be correct behavior
2. **Clean markdown**: No noise to remove — expected for well-formatted input
3. **CLI noise patterns**: Working well for box drawing, markers, filler

## Conclusion

**v0.1 product hypothesis获得初步支持：**

> 在包含 CLI presentation overhead 的真实场景中，agent-handoff 能够以 8-12% 的 token 节省保留 100% 关键信息，且下游 LLM 任务完成质量不受影响。

**但：**

> 对于已经是干净格式的输入（代码、investigation），compressor 不执行压缩。这是设计行为（保留结构），不是缺陷。

**证据级别：** INITIAL REAL-WORLD EVIDENCE (4 cases)
