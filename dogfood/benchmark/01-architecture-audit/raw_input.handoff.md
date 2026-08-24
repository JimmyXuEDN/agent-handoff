## Context Summary

架构审计报告 — agent-handoff v0.1 agent-handoff 是一个上下文转换层，用于 AI agent 之间的协作。项目目前处于 v0.1 早期开发阶段。 agent-handoff/

## Key Facts

- │   ├── config.py

## Key Decisions

- "we decided", "chose", "selected"

## Technical Details

- agent-handoff/
- src/agent_handoff/
- __init__.py
- cli.py
- compressor.py
- config.py
- profiles/
- base.py
- generic.py
- claude.py
- chatgpt.py
- mimo.py
- deepseek.py
- prompts/
- tests/
- test_cli.py
- test_compressor.py
- test_profiles.py
- examples/
- dogfood/
- benchmark/
- tests/test_cli.py
- tests/test_compressor.py
- tests/test_profiles.py
- src/auth/login.py
- src/auth/tokens.py
- src/models/user.py
- src/auth/{login,tokens}.py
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

```bash
handoff compress input.md -t claude
pbpaste | handoff compress -t chatgpt --stdout
```

```
tests/test_cli.py          5 tests   98% coverage
tests/test_compressor.py  10 tests   88% coverage
tests/test_profiles.py     5 tests  100% coverage
```

```python
def _remove_terminal_formatting(lines: list[str]) -> list[str]:
    # ...
    import re  # <-- 应该在模块顶部
    line = re.sub(r'\x1b\[[0-9;]*m', '', line)
```

```
- src/auth/login.py
- src/auth/tokens.py
- src/models/user.py
```

```
- src/auth/{login,tokens}.py, src/models/user.py
```

## Open Items

- `_extract_open_questions()` — 提取开放问题
