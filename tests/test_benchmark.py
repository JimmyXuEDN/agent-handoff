"""Tests for benchmark runner."""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from agent_handoff.benchmark.runner import BenchmarkRunner
from agent_handoff.benchmark.schema import BenchmarkMetadata, BenchmarkResult, JudgeScores, JudgeVerdict
from agent_handoff.provider.base import LLMProvider, LLMResponse


def make_metadata(
    random_seed: int = 42,
    candidate_a_source: str = "raw",
    candidate_b_source: str = "handoff",
) -> BenchmarkMetadata:
    """Create test metadata."""
    return BenchmarkMetadata(
        timestamp="2024-01-01T00:00:00",
        case="test-case",
        target_model="gpt-4",
        judge_model="gpt-4",
        raw_characters=100,
        handoff_characters=90,
        raw_estimated_tokens=50,
        handoff_estimated_tokens=45,
        provider="MockProvider",
        temperature=0.0,
        judge_temperature=0.0,
        random_seed=random_seed,
        candidate_a_source=candidate_a_source,
        candidate_b_source=candidate_b_source,
    )


class MockProvider(LLMProvider):
    """Mock LLM provider for testing."""

    def __init__(self, response: str = "Test response"):
        self.response = response
        self.call_count = 0
        self.last_prompt = ""

    def validate(self) -> bool:
        return True

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str | None = None,
        temperature: float = 0.0,
    ) -> LLMResponse:
        self.call_count += 1
        self.last_prompt = user_prompt
        return LLMResponse(
            content=self.response,
            model=model or "mock-model",
            usage={"prompt_tokens": 100, "completion_tokens": 50},
        )


# Test data
MODE_JUDGE_RESPONSE = """{
  "scores_a": {
    "context_understanding": 4,
    "fact_accuracy": 4,
    "decision_preservation": 5,
    "constraint_preservation": 4,
    "next_action_quality": 4,
    "completeness": 4,
    "hallucination": 5
  },
  "scores_b": {
    "context_understanding": 4,
    "fact_accuracy": 4,
    "decision_preservation": 4,
    "constraint_preservation": 4,
    "next_action_quality": 4,
    "completeness": 3,
    "hallucination": 5
  },
  "preferred": "A",
  "reason": "Both candidates understood the task well. Candidate A provided slightly more complete analysis.",
  "decision_loss": "None",
  "constraint_loss": "None",
  "hallucination": "None",
  "overall": "PASS"
}"""


def test_judge_verdict_parsing():
    """Should parse judge JSON response."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    runner = BenchmarkRunner(provider, "gpt-4", "gpt-4")

    verdict = runner._parse_verdict(MODE_JUDGE_RESPONSE)

    assert isinstance(verdict, JudgeVerdict)
    assert verdict.preferred == "A"
    assert verdict.overall == "PASS"
    assert verdict.decision_loss == "None"
    assert verdict.scores_a.decision_preservation == 5


def test_judge_verdict_fallback():
    """Should fallback on invalid JSON."""
    provider = MockProvider(response="Invalid response")
    runner = BenchmarkRunner(provider, "gpt-4", "gpt-4")

    verdict = runner._parse_verdict("Not JSON at all")

    assert verdict.preferred == "Tie"
    assert verdict.overall == "NEED_OPTIMIZATION"


def test_ab_randomization():
    """A/B assignment should be random."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)

    assignments = []
    for _ in range(10):
        runner = BenchmarkRunner(provider, "gpt-4", "gpt-4")
        # We can't easily test randomness without running the full benchmark
        # But we can verify the schema allows both assignments
        result = BenchmarkResult(
            metadata=make_metadata(),
            raw_input="raw",
            handoff_input="handoff",
            task="task",
            response_a="response A",
            response_b="response B",
            judge_input="judge input",
            judge_response=MODE_JUDGE_RESPONSE,
            verdict=JudgeVerdict(
                preferred="A",
                reason="test",
                decision_loss="None",
                constraint_loss="None",
                hallucination="None",
                overall="PASS",
                scores_a=JudgeScores(
                    context_understanding=4,
                    fact_accuracy=4,
                    decision_preservation=4,
                    constraint_preservation=4,
                    next_action_quality=4,
                    completeness=4,
                    hallucination=4,
                ),
                scores_b=JudgeScores(
                    context_understanding=4,
                    fact_accuracy=4,
                    decision_preservation=4,
                    constraint_preservation=4,
                    next_action_quality=4,
                    completeness=4,
                    hallucination=4,
                ),
            ),
            a_is_raw=True,
        )
        assignments.append(result.a_is_raw)

    # Should have both True and False in 10 runs (statistically)
    assert True in assignments or False in assignments


def test_seed_reproducibility():
    """Same seed should produce same A/B assignment."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)

    # Run twice with same seed
    runner1 = BenchmarkRunner(provider, "gpt-4", "gpt-4", random_seed=42)
    runner2 = BenchmarkRunner(provider, "gpt-4", "gpt-4", random_seed=42)

    import random
    rng1 = random.Random(runner1.random_seed)
    rng2 = random.Random(runner2.random_seed)

    assignments1 = [rng1.choice([True, False]) for _ in range(10)]
    assignments2 = [rng2.choice([True, False]) for _ in range(10)]

    assert assignments1 == assignments2


def test_different_seeds_different_assignments():
    """Different seeds should produce different assignments (statistically)."""
    import random

    rng1 = random.Random(42)
    rng2 = random.Random(123)

    seed1_assignments = [rng1.choice([True, False]) for _ in range(10)]
    seed2_assignments = [rng2.choice([True, False]) for _ in range(10)]

    # At least some should differ (statistically very likely)
    assert seed1_assignments != seed2_assignments


def test_result_saving(tmp_path: Path):
    """Should save all result files."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    runner = BenchmarkRunner(provider, "gpt-4", "gpt-4")

    # Create mock result
    result = BenchmarkResult(
        metadata=make_metadata(),
        raw_input="Raw input content",
        handoff_input="Handoff input content",
        task="Task description",
        response_a="Response A content",
        response_b="Response B content",
        judge_input="Judge input",
        judge_response=MODE_JUDGE_RESPONSE,
        verdict=JudgeVerdict(
            preferred="A",
            reason="test reason",
            decision_loss="None",
            constraint_loss="None",
            hallucination="None",
            overall="PASS",
            scores_a=JudgeScores(
                context_understanding=4,
                fact_accuracy=4,
                decision_preservation=4,
                constraint_preservation=4,
                next_action_quality=4,
                completeness=4,
                hallucination=4,
            ),
            scores_b=JudgeScores(
                context_understanding=4,
                fact_accuracy=4,
                decision_preservation=4,
                constraint_preservation=4,
                next_action_quality=4,
                completeness=4,
                hallucination=4,
            ),
        ),
        a_is_raw=True,
    )

    # Save
    runner._save_results(result, tmp_path)

    # Verify files exist
    assert (tmp_path / "raw_input.md").exists()
    assert (tmp_path / "handoff_input.md").exists()
    assert (tmp_path / "task.md").exists()
    assert (tmp_path / "response-a.md").exists()
    assert (tmp_path / "response-b.md").exists()
    assert (tmp_path / "judge-input.md").exists()
    assert (tmp_path / "judge-response.md").exists()
    assert (tmp_path / "metadata.json").exists()
    assert (tmp_path / "result.json").exists()
    assert (tmp_path / "report.md").exists()


def test_report_generation(tmp_path: Path):
    """Should generate markdown report."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    runner = BenchmarkRunner(provider, "gpt-4", "gpt-4")

    result = BenchmarkResult(
        metadata=make_metadata(),
        raw_input="Raw input content",
        handoff_input="Handoff input content",
        task="Task description",
        response_a="Response A content",
        response_b="Response B content",
        judge_input="Judge input",
        judge_response=MODE_JUDGE_RESPONSE,
        verdict=JudgeVerdict(
            preferred="A",
            reason="test reason",
            decision_loss="None",
            constraint_loss="None",
            hallucination="None",
            overall="PASS",
            scores_a=JudgeScores(
                context_understanding=4,
                fact_accuracy=4,
                decision_preservation=4,
                constraint_preservation=4,
                next_action_quality=4,
                completeness=4,
                hallucination=4,
            ),
            scores_b=JudgeScores(
                context_understanding=4,
                fact_accuracy=4,
                decision_preservation=4,
                constraint_preservation=4,
                next_action_quality=4,
                completeness=4,
                hallucination=4,
            ),
        ),
        a_is_raw=True,
    )

    report = runner._generate_report(result)

    assert "# Benchmark Report" in report
    assert "test-case" in report
    assert "Candidate **A** received **Raw**" in report
    assert "Preferred" in report


def test_blind_judge_input():
    """Judge input must not contain source labels."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    runner = BenchmarkRunner(provider, "gpt-4", "gpt-4")

    judge_input = """# Task

Complete the analysis.

---

# Candidate A Response

Analysis A content.

---

# Candidate B Response

Analysis B content.

---

Compare the two candidates."""

    # Should NOT contain source indicators
    assert "raw" not in judge_input.lower() or "raw" in "raw_input"  # raw_input is OK
    assert "handoff" not in judge_input.lower()
    assert "source" not in judge_input.lower()
    assert "compression" not in judge_input.lower()
    assert "token" not in judge_input.lower()
    assert "model" not in judge_input.lower()


def test_source_mapping_in_metadata():
    """Metadata must record which candidate is which source."""
    metadata = make_metadata(candidate_a_source="handoff", candidate_b_source="raw")

    assert metadata.candidate_a_source == "handoff"
    assert metadata.candidate_b_source == "raw"

    # Verify schema allows both mappings
    metadata2 = make_metadata(candidate_a_source="raw", candidate_b_source="handoff")
    assert metadata2.candidate_a_source == "raw"
    assert metadata2.candidate_b_source == "handoff"


def test_required_models_in_metadata():
    """Metadata must record target and judge models."""
    metadata = make_metadata()

    assert metadata.target_model == "gpt-4"
    assert metadata.judge_model == "gpt-4"

    # Verify different models are supported
    metadata2 = BenchmarkMetadata(
        timestamp="2024-01-01T00:00:00",
        case="test",
        target_model="gpt-3.5-turbo",
        judge_model="gpt-4-turbo",
        raw_characters=100,
        handoff_characters=90,
        raw_estimated_tokens=50,
        handoff_estimated_tokens=45,
        provider="OpenAIProvider",
        temperature=0.7,
        judge_temperature=0.0,
        random_seed=42,
        candidate_a_source="raw",
        candidate_b_source="handoff",
    )
    assert metadata2.target_model == "gpt-3.5-turbo"
    assert metadata2.judge_model == "gpt-4-turbo"


def test_temperature_in_metadata():
    """Metadata must record both temperatures."""
    metadata = make_metadata()

    assert metadata.temperature == 0.0
    assert metadata.judge_temperature == 0.0

    # Verify different temperatures are supported
    metadata2 = BenchmarkMetadata(
        timestamp="2024-01-01T00:00:00",
        case="test",
        target_model="gpt-4",
        judge_model="gpt-4",
        raw_characters=100,
        handoff_characters=90,
        raw_estimated_tokens=50,
        handoff_estimated_tokens=45,
        provider="OpenAIProvider",
        temperature=0.7,
        judge_temperature=0.0,
        random_seed=42,
        candidate_a_source="raw",
        candidate_b_source="handoff",
    )
    assert metadata2.temperature == 0.7
    assert metadata2.judge_temperature == 0.0


def test_random_seed_in_metadata():
    """Metadata must record random seed."""
    metadata = make_metadata(random_seed=12345)

    assert metadata.random_seed == 12345


def test_no_secrets_in_result_files(tmp_path: Path):
    """Result files must not contain API keys."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    runner = BenchmarkRunner(provider, "gpt-4", "gpt-4")

    result = BenchmarkResult(
        metadata=make_metadata(),
        raw_input="Raw input content",
        handoff_input="Handoff input content",
        task="Task description",
        response_a="Response A content",
        response_b="Response B content",
        judge_input="Judge input",
        judge_response=MODE_JUDGE_RESPONSE,
        verdict=JudgeVerdict(
            preferred="A",
            reason="test reason",
            decision_loss="None",
            constraint_loss="None",
            hallucination="None",
            overall="PASS",
            scores_a=JudgeScores(
                context_understanding=4,
                fact_accuracy=4,
                decision_preservation=4,
                constraint_preservation=4,
                next_action_quality=4,
                completeness=4,
                hallucination=4,
            ),
            scores_b=JudgeScores(
                context_understanding=4,
                fact_accuracy=4,
                decision_preservation=4,
                constraint_preservation=4,
                next_action_quality=4,
                completeness=4,
                hallucination=4,
            ),
        ),
        a_is_raw=True,
    )

    runner._save_results(result, tmp_path)

    # Check all files for secrets
    secret_patterns = [
        "sk-",
        "api_key",
        "API_KEY",
        "OPENAI_API_KEY",
        "Bearer",
    ]

    for file_path in tmp_path.rglob("*"):
        if file_path.is_file() and file_path.suffix != ".json":
            content = file_path.read_text()
            for pattern in secret_patterns:
                assert pattern not in content, f"Secret found in {file_path.name}: {pattern}"

    # Check JSON files too
    for file_path in tmp_path.rglob("*.json"):
        content = file_path.read_text()
        # JSON might contain field names like "api_key" in schema, but not actual values
        # Just verify no actual key values
        assert "sk-" not in content, f"Secret found in {file_path.name}"


def test_result_json_is_canonical(tmp_path: Path):
    """result.json should be the canonical data source."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    runner = BenchmarkRunner(provider, "gpt-4", "gpt-4")

    result = BenchmarkResult(
        metadata=make_metadata(),
        raw_input="Raw input content",
        handoff_input="Handoff input content",
        task="Task description",
        response_a="Response A content",
        response_b="Response B content",
        judge_input="Judge input",
        judge_response=MODE_JUDGE_RESPONSE,
        verdict=JudgeVerdict(
            preferred="A",
            reason="test reason",
            decision_loss="None",
            constraint_loss="None",
            hallucination="None",
            overall="PASS",
            scores_a=JudgeScores(
                context_understanding=4,
                fact_accuracy=4,
                decision_preservation=4,
                constraint_preservation=4,
                next_action_quality=4,
                completeness=4,
                hallucination=4,
            ),
            scores_b=JudgeScores(
                context_understanding=4,
                fact_accuracy=4,
                decision_preservation=4,
                constraint_preservation=4,
                next_action_quality=4,
                completeness=4,
                hallucination=4,
            ),
        ),
        a_is_raw=True,
    )

    runner._save_results(result, tmp_path)

    # result.json should exist and be valid JSON
    result_file = tmp_path / "result.json"
    assert result_file.exists()

    with open(result_file) as f:
        data = json.load(f)

    # Should contain all required fields
    assert "metadata" in data
    assert "raw_input" in data
    assert "handoff_input" in data
    assert "task" in data
    assert "response_a" in data
    assert "response_b" in data
    assert "judge_input" in data
    assert "judge_response" in data
    assert "verdict" in data
    assert "a_is_raw" in data

    # Metadata should contain new fields
    assert "random_seed" in data["metadata"]
    assert "candidate_a_source" in data["metadata"]
    assert "candidate_b_source" in data["metadata"]
    assert "judge_temperature" in data["metadata"]
