"""Tests for CLI interface."""

from pathlib import Path
from typer.testing import CliRunner

from agent_handoff.cli import app

runner = CliRunner()


def test_cli_version():
    """CLI should show version."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_cli_compress(tmp_path: Path):
    """CLI should compress a file and create output."""
    input_file = tmp_path / "test.md"
    input_file.write_text("# Test\n\nPlease do something.\n")

    result = runner.invoke(app, ["compress", str(input_file)])
    assert result.exit_code == 0

    output_file = tmp_path / "test.handoff.md"
    assert output_file.exists()
    content = output_file.read_text()
    # v0.1 preserves original structure
    assert "# Test" in content
    assert "Please do something" in content


def test_cli_compress_with_target(tmp_path: Path):
    """CLI should accept target option."""
    input_file = tmp_path / "test.md"
    input_file.write_text("# Test\n\nDo something.\n")

    result = runner.invoke(app, ["compress", str(input_file), "--target", "claude"])
    assert result.exit_code == 0


def test_cli_invalid_target(tmp_path: Path):
    """CLI should reject invalid target."""
    input_file = tmp_path / "test.md"
    input_file.write_text("# Test\n")

    result = runner.invoke(app, ["compress", str(input_file), "--target", "invalid"])
    assert result.exit_code == 1
    assert "Unknown target" in result.output


def test_cli_file_not_found():
    """CLI should handle missing file."""
    result = runner.invoke(app, ["compress", "nonexistent.md"])
    assert result.exit_code == 1
    assert "not found" in result.output.lower() or "Error" in result.output
