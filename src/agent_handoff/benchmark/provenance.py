"""Provenance anchors for experiment metadata.

Every benchmark run records which compressor version, prompt text, evaluator
code, and compression configuration produced it, plus content hashes of all
artifacts. Derived metrics must be recomputable from evidence + versioned
scripts, which requires these anchors to be content-based, not hand-declared.
"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from pathlib import Path

import agent_handoff

_BENCHMARK_DIR = Path(__file__).resolve().parent  # src/agent_handoff/benchmark


def text_sha256(text: str) -> str:
    """Return full sha256 hex digest of a string."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def short_sha256(text: str) -> str:
    """Return first 12 hex chars of sha256 for compact version anchors."""
    return text_sha256(text)[:12]


def locate_repo_file(relative_path: str) -> Path | None:
    """Locate a repo-level file by walking up from this package."""
    for parent in [_BENCHMARK_DIR, *_BENCHMARK_DIR.parents]:
        candidate = parent / relative_path
        if candidate.exists():
            return candidate
    return None


def file_sha256(path: Path) -> str | None:
    """Return sha256 hex digest of a file's bytes, or None if unreadable."""
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def compressor_version() -> str:
    """Installed agent-handoff package version."""
    return agent_handoff.__version__


def prompt_version() -> str:
    """Content hash of prompts/compress.md ('unknown' if not found)."""
    path = locate_repo_file("prompts/compress.md")
    if path is None:
        return "unknown"
    digest = file_sha256(path)
    return digest[:12] if digest else "unknown"


def evaluator_version() -> str:
    """Content hash of the evaluator package source."""
    evaluator_dir = _BENCHMARK_DIR.parent / "evaluator"
    chunks: list[bytes] = []
    for py_file in sorted(evaluator_dir.glob("*.py")):
        try:
            chunks.append(py_file.read_bytes())
        except OSError:
            pass
    if not chunks:
        return "unknown"
    return hashlib.sha256(b"\x00".join(chunks)).hexdigest()[:12]


def new_run_id(case_name: str) -> str:
    """Generate a unique run id: UTC timestamp + case + random suffix.

    The random suffix guarantees uniqueness even for same-second runs; the
    per-run seed is recorded separately in metadata.
    """
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    suffix = uuid.uuid4().hex[:6]
    return f"{ts}-{case_name}-{suffix}"


def source_artifact_hash(task_text: str, raw_text: str) -> str:
    """Hash over the benchmark case source bundle (task.md || NUL || raw_input.md)."""
    return text_sha256(task_text + "\x00" + raw_text)
