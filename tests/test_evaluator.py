"""Tests for evaluation subsystem."""

from pathlib import Path

from typer.testing import CliRunner

from agent_handoff.cli import app
from agent_handoff.evaluator import EvaluationResult, evaluate, generate_report
from agent_handoff.evaluator.schema import PreservationMetrics, QualityScores

runner = CliRunner()


# Test data
RAW_INPUT = """# Authentication System

Please implement JWT authentication.

## Decisions

- We decided to use JWT for tokens
- Chose PostgreSQL for storage
- Selected bcrypt for passwords

## Tasks

- [ ] Implement login endpoint
- [ ] Add token refresh
- [ ] Create user registration

## Technical Details

Files: `src/auth/login.py`, `src/auth/tokens.py`

Configuration:
```python
SECRET_KEY = "dev-key-123"
```

## Constraints

- Must not store passwords in plain text
- Cannot use weak hashing
"""

HANDOFF_INPUT = """# Authentication System

## Decisions

- We decided to use JWT for tokens
- Chose PostgreSQL for storage

## Tasks

- [ ] Implement login endpoint
- [ ] Add token refresh

## Technical Details

Files: `src/auth/login.py`

```python
SECRET_KEY = "dev-key-123"
```
"""


def test_evaluate_basic():
    """Basic evaluation should work."""
    result = evaluate(raw=RAW_INPUT, handoff=HANDOFF_INPUT, case_name="test")
    assert isinstance(result, EvaluationResult)
    assert result.case_name == "test"
    assert result.raw_size > 0
    assert result.handoff_size > 0
    assert result.compression_ratio > 0


def test_evaluate_preservation():
    """Should measure preservation correctly."""
    result = evaluate(raw=RAW_INPUT, handoff=HANDOFF_INPUT)
    p = result.preservation

    # Facts should be partially preserved
    assert p.facts_found > 0
    assert p.facts_total > 0

    # Decisions should be partially preserved
    assert p.decisions_found > 0
    assert p.decisions_total > 0


def test_evaluate_verdict():
    """Should determine verdict."""
    result = evaluate(raw=RAW_INPUT, handoff=HANDOFF_INPUT)
    assert result.verdict in ["STRONG PASS", "PASS", "NEED REVIEW", "FAIL"]
    assert len(result.verdict_reason) > 0


def test_evaluate_with_quality():
    """Should accept quality scores."""
    quality = QualityScores(
        context_understanding=4,
        fact_accuracy=4,
        decision_preservation=5,
        next_action_quality=4,
        completeness=3,
        cognitive_load=5,
        hallucination=5,
    )
    result = evaluate(raw=RAW_INPUT, handoff=HANDOFF_INPUT, quality=quality)
    assert result.quality is not None
    assert result.quality.decision_preservation == 5


def test_generate_report():
    """Should generate markdown report."""
    result = evaluate(raw=RAW_INPUT, handoff=HANDOFF_INPUT, case_name="test-case")
    report = generate_report(result)

    assert "# Handoff Evaluation Report" in report
    assert "test-case" in report
    ## Preservation Score" in report
    assert "Verdict" in report


def test_generate_report_with_quality():
    """Should include quality scores in report."""
    quality = QualityScores(
        context_understanding=4,
        fact_accuracy=4,
        decision_preservation=5,
        next_action_quality=4,
        completeness=3,
        cognitive_load=5,
        hallucination=5,
    )
    result = evaluate(raw=RAW_INPUT, handoff=HANDOFF_INPUT, quality=quality)
    report = generate_report(result)

    assert "Quality Scores" in report
    assert "Context understanding" in report


def test_cli_evaluate(tmp_path: Path):
    """CLI evaluate command should work."""
    raw_file = tmp_path / "raw.md"
    handoff_file = tmp_path / "handoff.md"
    output_file = tmp_path / "report.md"

    raw_file.write_text(RAW_INPUT)
    handoff_file.write_text(HANDOFF_INPUT)

    result = runner.invoke(app, [
        "evaluate",
        "--raw", str(raw_file),
        "--handoff", str(handoff_file),
        "--case", "cli-test",
        "--output", str(output_file),
    ])

    assert result.exit_code == 0
    assert output_file.exists()

    report = output_file.read_text()
    assert "cli-test" in report


def test_cli_evaluate_missing_file():
    """CLI should handle missing files."""
    result = runner.invoke(app, [
        "evaluate",
        "--raw", "nonexistent.md",
        "--handoff", "also-nonexistent.md",
    ])

    assert result.exit_code == 1
