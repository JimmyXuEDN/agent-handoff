# Case 06: Claude CLI Real-World

**Category:** Real-world handoff
**Difficulty:** Medium
**Expected time:** 10 minutes

## Why This Case Exists

This is the first **real-world golden case** for agent-handoff.

Previous benchmark cases used clean, well-formatted documents. But the actual product scenario is:

```
Claude Code (with CLI noise)
    ↓
copy full response
    ↓
paste to ChatGPT/Mimo
    ↓
Agent continues work
```

This case simulates that exact workflow.

## Simulated Workflow

A developer uses Claude Code to audit the Stooland booking platform. Claude produces a typical response with:

- CLI tool banners (⏺ markers)
- Box drawing characters (tables)
- Verbose progress messages
- Repetitive explanations
- Code blocks with file paths
- Test results
- Architecture findings

The developer copies this entire output and pastes it to another AI agent for further analysis.

## Content Categories

### Presentation Noise (Should Be Removed)

| Category | Example | Why Remove |
|----------|---------|------------|
| CLI markers | `⏺ I'll analyze...` | Not semantic |
| Box drawing | `┌─────────────┐` | Visual formatting |
| Progress messages | `Let me check...` | Redundant |
| Verbose transitions | `Now let me...` | Filler |
| Repetitive explanations | Same point restated | Token waste |

### Semantic Information (Must Preserve)

| Category | Example | Why Preserve |
|----------|---------|--------------|
| Architecture decisions | PostgreSQL + async SQLAlchemy | Core context |
| File paths | `src/app/services/booking.py` | Technical reference |
| Bug findings | Race condition in booking | Critical information |
| Code snippets | `check_availability()` function | Implementation detail |
| Test results | 10/12 passed | Status information |
| Git commits | `a1b2c3d feat: add payment...` | History context |
| Constraints | Unique constraint on user_id | Design limitation |
| Unresolved questions | SELECT FOR UPDATE? | Open items |

## Expected Compressor Behavior

### Should Remove

- `⏺` CLI markers
- Box drawing characters (`┌─┐│└┘`)
- `Let me examine...`, `Now let me check...`
- `I can see the...`, `Found it!`
- Redundant progress updates
- Duplicate explanations

### Must Preserve

- All code blocks (verbatim)
- File paths (`src/app/...`)
- Function names (`check_availability()`)
- Bug descriptions
- Architecture decisions
- Test results
- Git commit hashes
- Constraints and limitations

## Validation Criteria

After compression, verify:

1. All 6 bugs are still identifiable
2. File paths are preserved
3. Code blocks are intact
4. Decisions are retained
5. CLI noise is removed
6. Compression ratio > 10%
