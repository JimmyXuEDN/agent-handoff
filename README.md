# agent-handoff

A context transformation layer for AI agent collaboration.

`agent-handoff` converts long, human-oriented LLM outputs into compact, structured context packets optimized for another AI agent.

## Motivation

Modern AI workflows increasingly involve multiple AI agents working together.

A common workflow:
cat > README.md <<'EOF'
# agent-handoff

A context transformation layer for AI agent collaboration.

`agent-handoff` converts long, human-oriented LLM outputs into compact, structured context packets optimized for another AI agent.

## Motivation

Modern AI workflows increasingly involve multiple AI agents working together.

A common workflow:

Claude Code
|
| copy full response
v
ChatGPT / DeepSeek / Mimo
|
v
Analysis, audit, implementation

However, direct copy-paste between AI agents creates unnecessary context overhead.

CLI-based AI tools often generate human-oriented output:

- ASCII tables
- box drawing characters
- excessive whitespace
- redundant separators
- terminal formatting

These formats are readable by humans but inefficient for LLM context consumption.

## Design Principle

agent-handoff is not a traditional summarization tool.

Its goal:

> Preserve everything another AI agent needs to continue the work, while removing presentation overhead.

Preserve:

- decisions
- facts
- constraints
- tasks
- unresolved questions
- technical references

Remove:

- repeated explanations
- conversational noise
- terminal formatting
- redundant structure

## Core Concept

Agent A Output
|
v
agent-handoff
|
v
Agent B Context

## Supported Targets

Planned:

- generic
- claude
- chatgpt
- mimo
- deepseek

## Status

Early development: v0.1

Focus:

- CLI workflow
- Markdown processing
- Context compression
- LLM-friendly output

## License

MIT
