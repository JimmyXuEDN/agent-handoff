# agent-handoff

A context transformation layer for AI agent collaboration.

`agent-handoff` converts long, human-oriented LLM outputs into compact, structured context packets optimized for another AI agent.

## Installation

```bash
pip install -e ".[dev]"
```

## Usage

```bash
# Compress with default target (generic)
handoff compress input.md

# Compress for specific AI agent
handoff compress input.md -t claude
handoff compress input.md -t chatgpt
handoff compress input.md -t mimo
handoff compress input.md -t deepseek

# Show version
handoff --version
```

### Example

Input (`auth-spec.md`):

```markdown
# Authentication System

Please implement JWT authentication.

## Decisions
- Use JWT tokens
- PostgreSQL for storage

## Tasks
- [ ] Login endpoint
- [ ] Token refresh

## Notes
This is very important and we need to finish soon.
```

Run:

```bash
handoff compress auth-spec.md -t claude
```

Output (`auth-spec.handoff.md`):

```markdown
## Objective
Implement JWT authentication.

## Context Summary
Authentication System Please implement JWT authentication.

## Key Facts
- PostgreSQL for storage

## Key Decisions
- Use JWT tokens

## Open Items
- Login endpoint
- Token refresh
```

Token statistics:

```
┌───────────┬───────┐
│ Before    │ 45    │
│ After     │ 32    │
│ Reduction │ 28.9% │
└───────────┴───────┘
```

## How It Works

agent-handoff transforms verbose LLM output into compact context by:

1. **Extracting** key information (facts, decisions, tasks, constraints)
2. **Removing** presentation overhead (ASCII tables, box drawing, filler text)
3. **Structuring** into a standardized format optimized for AI agents

### Output Sections

- **Objective** — What the receiving agent should do
- **Context Summary** — Background and starting state
- **Key Facts** — Concrete information and data
- **Key Decisions** — Choices made and rationale
- **Current State** — Progress and implementation status
- **Technical Details** — File paths, code, configurations
- **Open Items** — Tasks, questions, next steps
- **Constraints & Requirements** — Limitations and rules

## Design Principle

agent-handoff is not a traditional summarization tool.

Its goal:

> Preserve everything another AI agent needs to continue the work, while removing presentation overhead.

**Preserve:**
- decisions
- facts
- constraints
- tasks
- unresolved questions
- technical references

**Remove:**
- terminal formatting (ASCII tables, box drawing)
- repeated explanations
- conversational noise
- redundant structure

## Target Profiles

Each target optimizes output for a specific AI agent:

| Target | Code References | Use Case |
|--------|----------------|----------|
| `generic` | No | Default, works with any agent |
| `claude` | Yes | Structured reasoning, technical detail |
| `chatgpt` | No | Concise, structured input |
| `mimo` | Yes | Compact, minimal overhead |
| `deepseek` | Yes | Technical, explicit references |

## Development

```bash
# Run tests
pytest

# Lint
ruff check src/ tests/

# Type check
mypy src/agent_handoff
```

## License

MIT
