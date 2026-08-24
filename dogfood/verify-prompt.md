# Dogfood 验证指南

## 验证目标

测试压缩后的上下文是否能让另一个 AI agent 更快进入状态。

## 验证场景

### 场景 A：Claude 审计 → ChatGPT 继续修复

1. 复制 `dogfood/claude-audit.handoff.md` 的内容
2. 打开 ChatGPT
3. 粘贴内容，然后问：

```
基于以上上下文，请：
1. 总结当前项目状态
2. 列出需要立即修复的问题
3. 为 P0 问题（import re 位置）提供修复方案
```

4. 记录 ChatGPT 的响应质量（1-5 分）

### 场景 B：Stooland 报告 → Mimo 继续开发

1. 复制 `dogfood/stooland-phase.handoff.md` 的内容
2. 打开 Mimo
3. 粘贴内容，然后问：

```
基于以上上下文，请：
1. 描述这个项目的核心功能
2. 列出 Phase 2 需要改进的地方
3. 为预订冲突检测问题提供解决方案
```

4. 记录 Mimo 的响应质量（1-5 分）

### 场景 C：Mimo Session → ChatGPT 继续开发

1. 复制 `dogfood/mimo-session.handoff.md` 的内容
2. 打开 ChatGPT
3. 粘贴内容，然后问：

```
基于以上上下文，请：
1. 总结已实现的功能
2. 列出需要改进的地方
3. 为 Token 刷新机制提供实现方案
```

4. 记录 ChatGPT 的响应质量（1-5 分）

## 评估标准

- **5 分**：AI 立即理解上下文，提供精准、可执行的方案
- **4 分**：AI 理解大部分上下文，方案基本可用
- **3 分**：AI 理解部分上下文，需要补充信息
- **2 分**：AI 理解有限，方案需要大量修改
- **1 分**：AI 几乎不理解上下文，需要重新提供信息

## 对比基准

为了对比，也可以用原始未压缩的文件做同样的测试：

- `dogfood/claude-audit.md` vs `dogfood/claude-audit.handoff.md`
- `dogfood/stooland-phase.md` vs `dogfood/stooland-phase.handoff.md`
- `dogfood/mimo-session.md` vs `dogfood/mimo-session.handoff.md`

## 记录结果

请在下方记录你的验证结果：

### 场景 A 结果
- 原始文件响应评分：
- 压缩文件响应评分：
- 备注：

### 场景 B 结果
- 原始文件响应评分：
- 压缩文件响应评分：
- 备注：

### 场景 C 结果
- 原始文件响应评分：
- 压缩文件响应评分：
- 备注：
