# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`agent-handoff` is a context transformation layer for AI agent collaboration. It converts long, human-oriented LLM outputs into compact, structured context packets optimized for another AI agent.

**Status:** Early development (v0.1)

## Design Principles

This is NOT a summarization tool. The goal is to preserve everything another AI agent needs to continue work, while removing presentation overhead.

**Preserve:** decisions, facts, constraints, tasks, unresolved questions, technical references
**Remove:** repeated explanations, conversational noise, terminal formatting, redundant structure

## Commands

```bash
# Install dependencies
pip install -e ".[dev]"

# Run the CLI
handoff compress <input> -t <target>

# Run tests
pytest

# Run a single test
pytest tests/test_specific.py::test_function_name

# Lint
ruff check src/ tests/

# Type check
mypy src/agent_handoff
```

## Architecture

```
src/agent_handoff/
├── cli.py          # Typer CLI entry point
├── profiles/       # Target agent profiles (Pydantic models)
│   ├── base.py     # Profile and OutputFormat schemas
│   ├── generic.py  # Generic target
│   ├── claude.py   # Anthropic Claude
│   ├── chatgpt.py  # OpenAI ChatGPT
│   ├── mimo.py     # Xiaomi Mimo
│   └── deepseek.py # DeepSeek
├── compress.py     # Core compression engine
└── main.py         # Package init and orchestration
```

## Key Components

- **Profile** (`profiles/base.py`) — Pydantic model defining target agent capabilities (formatting rules, code reference preservation, emphasis priorities)
- **compress.md** (`prompts/`) — Core compression instruction with pipeline: Extract → Deduplicate → Consolidate → Abstract → Structure → Validate
- **CLI** (`cli.py`) — Typer app with `compress` command

## Target Profiles

Capability-oriented profiles (not model-version-specific):
- `generic` — Default, works with any agent
- `claude` — Structured reasoning, explicit constraints, preserves code references
- `chatgpt` — Concise structured input, no code references
- `mimo` — Compact context, minimal overhead
- `deepseek` — Structured technical with code references

## Compression Pipeline

The compression instruction (`prompts/compress.md`) defines a 6-step pipeline:
1. **Extract** — Parse input, identify all preserve categories
2. **Deduplicate** — Merge repeated information
3. **Consolidate** — Group related facts
4. **Abstract** — Replace verbose descriptions with technical terms
5. **Structure** — Organize into output sections
6. **Validate** — Verify self-contained, unambiguous, actionable output
