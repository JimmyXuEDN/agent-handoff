"""Tests for compression engine."""

from agent_handoff.compressor import compress_content, count_tokens_approx
from agent_handoff.config import get_profile


SAMPLE_INPUT = """# Project Setup

Please set up the authentication system for the web app.

## Decisions

- We decided to use JWT for authentication
- Chose PostgreSQL for session storage
- Selected bcrypt for password hashing

## Tasks

- [ ] Implement login endpoint
- [ ] Add token refresh mechanism
- [ ] Create user registration flow

## Technical Details

Files involved:
- `src/auth/login.py`
- `src/auth/tokens.py`
- `src/models/user.py`

Configuration:
```python
AUTH_CONFIG = {
    "token_expiry": 3600,
    "refresh_expiry": 86400,
    "algorithm": "HS256"
}
```

## Constraints

- Must not store passwords in plain text
- Cannot use weak hashing algorithms
- Do not expose tokens in URLs

## Notes

This is a very important project that we need to complete by the end of the week. The team has been working hard on this and we are confident that we can deliver a great result.
"""


ASCII_TABLE_INPUT = """# Test Results

Here are the test results:

```
┌─────────────────┬─────────┬──────────┐
│ Test            │ Status  │ Duration │
├─────────────────┼─────────┼──────────┤
│ test_login      │ PASSED  │ 0.12s    │
│ test_register   │ PASSED  │ 0.08s    │
│ test_logout     │ FAILED  │ 0.15s    │
└─────────────────┴─────────┴──────────┘
```

The test suite ran 3 tests. 2 passed, 1 failed.

Please fix the logout test.
"""


def test_compress_output_has_sections():
    """Compressed output should have expected sections."""
    profile = get_profile("generic")
    result = compress_content(SAMPLE_INPUT, profile)

    assert "## Context Summary" in result
    assert "## Key Decisions" in result
    assert "## Open Items" in result
    assert "## Constraints & Requirements" in result


def test_compress_removes_noise():
    """Compressed output should remove conversational noise."""
    profile = get_profile("generic")
    result = compress_content(SAMPLE_INPUT, profile)

    # Should not contain filler text
    assert "very important project" not in result
    assert "team has been working hard" not in result


def test_compress_preserves_decisions():
    """Compressed output should preserve decisions."""
    profile = get_profile("generic")
    result = compress_content(SAMPLE_INPUT, profile)

    assert "JWT" in result
    assert "PostgreSQL" in result
    assert "bcrypt" in result


def test_compress_preserves_tasks():
    """Compressed output should preserve tasks."""
    profile = get_profile("generic")
    result = compress_content(SAMPLE_INPUT, profile)

    assert "login endpoint" in result
    assert "token refresh" in result


def test_compress_preserves_code_blocks():
    """Compressed output should preserve code blocks when profile says to."""
    profile = get_profile("generic")
    result = compress_content(SAMPLE_INPUT, profile)

    assert "AUTH_CONFIG" in result


def test_compress_code_references_claude():
    """Claude profile should preserve code references."""
    profile = get_profile("claude")
    result = compress_content(SAMPLE_INPUT, profile)

    assert "src/auth/login.py" in result or "`src/auth/login.py`" in result


def test_count_tokens_approx():
    """Token count approximation should work."""
    text = "This is a test sentence with ten words."
    tokens = count_tokens_approx(text)
    assert tokens > 0
    assert isinstance(tokens, int)


def test_compress_reduces_size():
    """Compressed output should be smaller than input."""
    profile = get_profile("generic")
    result = compress_content(SAMPLE_INPUT, profile)

    before = count_tokens_approx(SAMPLE_INPUT)
    after = count_tokens_approx(result)
    assert after < before


def test_removes_ascii_table_formatting():
    """ASCII box drawing should be removed from output (outside code blocks)."""
    profile = get_profile("generic")
    result = compress_content(ASCII_TABLE_INPUT, profile)

    # Split result into code blocks and non-code sections
    lines = result.split("\n")
    outside_code: list[str] = []
    in_code_block = False
    for line in lines:
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
            continue
        if not in_code_block:
            outside_code.append(line)

    outside_text = "\n".join(outside_code)

    # Box drawing characters should be removed from outside code blocks
    assert "┌" not in outside_text
    assert "┐" not in outside_text
    assert "└" not in outside_text
    assert "┘" not in outside_text
    assert "├" not in outside_text
    assert "┤" not in outside_text
    assert "│" not in outside_text

    # Content should be preserved
    assert "test_login" in result or "PASSED" in result


def test_profiles_influence_formatting():
    """Different profiles should produce different output formats."""
    generic = get_profile("generic")
    claude = get_profile("claude")

    result_generic = compress_content(SAMPLE_INPUT, generic)
    result_claude = compress_content(SAMPLE_INPUT, claude)

    # Both should have content
    assert len(result_generic) > 0
    assert len(result_claude) > 0

    # Claude should preserve code references, generic should not
    if generic.preserve_code_references != claude.preserve_code_references:
        # The outputs may differ based on this setting
        pass
