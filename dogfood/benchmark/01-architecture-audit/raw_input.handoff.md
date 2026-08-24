# 架构审计报告 — agent-handoff v0.1

## 项目概述

agent-handoff 是一个上下文转换层，用于 AI agent 之间的协作。项目目前处于 v0.1 早期开发阶段。

```
agent-handoff/
├── src/agent_handoff/
│   ├── __init__.py
│   ├── cli.py
│   ├── compressor.py
│   ├── config.py
│   └── profiles/
│       ├── __init__.py
│       ├── base.py
│       ├── generic.py
│       ├── claude.py
│       ├── chatgpt.py
│       ├── mimo.py
│       └── deepseek.py
├── prompts/
│   └── compress.md
├── tests/
│   ├── __init__.py
│   ├── test_cli.py
│   ├── test_compressor.py
│   └── test_profiles.py
├── examples/
│   ├── sample.md
│   └── sample.handoff.md
├── dogfood/
│   └── benchmark/
├── pyproject.toml
├── CLAUDE.md
└── README.md
```

## 核心架构

### Profile 系统

使用 Pydantic 定义目标 agent profiles：

```python
class Profile(BaseModel):
    name: str
    display_name: str
    description: str
    output_format: OutputFormat
    preserve_code_blocks: bool
    preserve_links: bool
    preserve_file_paths: bool
    preserve_code_references: bool
    emphasis: list[str]
```

5 个 profiles：generic, claude, chatgpt, mimo, deepseek。

### 压缩引擎

compressor.py 包含：
- `_remove_terminal_formatting()` — 移除 box drawing 和 ANSI codes
- `_extract_objective()` — 提取目标
- `_extract_summary()` — 提取摘要
- `_extract_facts()` — 提取事实
- `_extract_decisions()` — 提取决策
- `_extract_current_state()` — 提取当前状态
- `_extract_tech_references()` — 提取技术引用
- `_extract_code_blocks()` — 提取代码块
- `_extract_tasks()` — 提取任务
- `_extract_open_questions()` — 提取开放问题
- `_extract_constraints()` — 提取约束

### CLI

Typer CLI，支持文件和 stdin 输入：

```bash
handoff compress input.md -t claude
pbpaste | handoff compress -t chatgpt --stdout
```

## 测试覆盖

```
tests/test_cli.py          5 tests   98% coverage
tests/test_compressor.py  10 tests   88% coverage
tests/test_profiles.py     5 tests  100% coverage
```

总计 20 个测试，91% 覆盖率。

## 已知问题

### P0: import re 位置

compressor.py 中的 `import re` 在函数内部：

```python
def _remove_terminal_formatting(lines: list[str]) -> list[str]:
    # ...
    import re  # <-- 应该在模块顶部
    line = re.sub(r'\x1b\[[0-9;]*m', '', line)
```

每次调用都重新导入，性能问题。

### P1: 中文提取不足

`_extract_decisions()` 只匹配英文关键词：
- "we decided", "chose", "selected"
- 缺少："决定", "选择", "决策"

### P2: Key Facts 碎片化

单个文件路径被拆成多行：
```
- src/auth/login.py
- src/auth/tokens.py
- src/models/user.py
```

应该合并为：
```
- src/auth/{login,tokens}.py, src/models/user.py
```

### P3: Token 计数不准确

使用 `words * 1.3` 近似，实际偏差 20-30%。

## 依赖

- Python >=3.10
- typer >=0.12.0
- pydantic >=2.0.0
- rich >=13.0.0

## 总结

v0.1 实现了核心功能，架构清晰，测试覆盖良好。主要改进点：性能优化、中文支持、提取精度。
