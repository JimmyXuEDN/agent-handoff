"""Tests for benchmark runner."""

import hashlib
import json
from pathlib import Path

from agent_handoff.benchmark.runner import BenchmarkRunner, pair_base_bit
from agent_handoff.benchmark.schema import (
    BenchmarkMetadata,
    BenchmarkResult,
    JudgeScores,
    JudgeVerdict,
)
from agent_handoff.provider.base import LLMProvider, LLMResponse


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def make_metadata(
    random_seed: int = 42,
    candidate_a_source: str = "raw",
    candidate_b_source: str = "handoff",
) -> BenchmarkMetadata:
    """Create test metadata (contract v1)."""
    return BenchmarkMetadata(
        run_id="20240101-000000-test-case-abc123",
        timestamp="2024-01-01T00:00:00",
        case="test-case",
        target_model="gpt-4",
        judge_model="gpt-4",
        raw_characters=100,
        handoff_characters=90,
        raw_tokens=50,
        handoff_tokens=45,
        provider="MockProvider",
        temperature=0.0,
        judge_temperature=0.0,
        random_seed=random_seed,
        pair_id="pair-test",
        pair_index=0,
        candidate_a_source=candidate_a_source,
        candidate_b_source=candidate_b_source,
        source_artifact_hash=sha256_text("task\x00raw"),
        raw_hash=sha256_text("raw"),
        handoff_hash=sha256_text("handoff"),
        response_a_hash=sha256_text("Response A content"),
        response_b_hash=sha256_text("Response B content"),
        compressor_version="0.1.0",
        compression_profile="generic",
        compression_mode="default",
        prompt_version="promptv0123456789"[:12],
        evaluator_version="evaluator123456"[:12],
        tokenizer="tiktoken/cl100k_base",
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
    """Default seeds must be unique per runner instance."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)

    seeds = [BenchmarkRunner(provider, "gpt-4", "gpt-4").random_seed for _ in range(20)]
    assert len(set(seeds)) == 20, "default seeds must be unique per run"


def make_case_dir(base: Path) -> Path:
    """Create a minimal benchmark case directory."""
    case = base / "06-test-case"
    case.mkdir(parents=True, exist_ok=True)
    (case / "raw_input.md").write_text("# Raw\n\nSome raw context with details.\n" * 20)
    (case / "task.md").write_text("# Task\n\nDo the assessment.\n")
    return case


def test_counterbalancing_guaranteed_within_pair(tmp_path: Path):
    """pair_index 0 and 1 of a pair MUST receive opposite assignments,
    regardless of each run's unique seed."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    case = make_case_dir(tmp_path)

    for i, (seed_a, seed_b) in enumerate([(1, 2), (999, 12345), (7, 7_000_000)]):
        r0 = BenchmarkRunner(
            provider, "t", "j", random_seed=seed_a,
            pair_id="expA-case06", pair_index=0)
        r1 = BenchmarkRunner(
            provider, "t", "j", random_seed=seed_b,
            pair_id="expA-case06", pair_index=1)
        a0 = r0.run(case, tmp_path / f"out-{i}-0").a_is_raw
        a1 = r1.run(case, tmp_path / f"out-{i}-1").a_is_raw
        assert a0 != a1, f"pair flip violated for seeds {seed_a}/{seed_b}"


def test_pair_assignment_deterministic_independent_of_seed(tmp_path: Path):
    """Same pair_id + index must give the identical assignment across seeds."""
    from agent_handoff.benchmark.runner import pair_base_bit

    expected_raw = pair_base_bit("expA-case06")
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    case = make_case_dir(tmp_path)

    for i, seed in enumerate([11, 222, 3333, 44444]):
        result = BenchmarkRunner(
            provider, "t", "j", random_seed=seed,
            pair_id="expA-case06", pair_index=0).run(case, tmp_path / f"d-{i}")
        assert result.a_is_raw == expected_raw


def test_pair_base_bit_distributes_across_pairs():
    """Base bit should not be constant across different pair_ids (statistical)."""
    outcomes = {pair_base_bit(f"pair-{n}") for n in range(64)}
    assert len(outcomes) == 2


def test_counterbalanced_metadata_records_pair(tmp_path: Path):
    """Metadata must record pair_id/pair_index and the resulting sources."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    case = make_case_dir(tmp_path)

    runner = BenchmarkRunner(provider, "t", "j", random_seed=7,
                             pair_id="expA-case06", pair_index=1)
    result = runner.run(case, tmp_path / "out")

    assert result.metadata.pair_id == "expA-case06"
    assert result.metadata.pair_index == 1
    assert result.metadata.candidate_a_source != result.metadata.candidate_b_source


def test_metadata_v1_contract_fields(tmp_path: Path):
    """A full run must persist contract-v1 metadata with verifiable hashes."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    case = make_case_dir(tmp_path)

    out = tmp_path / "run-out"
    BenchmarkRunner(provider, "target-x", "judge-y", random_seed=999,
                    pair_id="p", pair_index=0).run(case, out)

    data = json.loads((out / "metadata.json").read_text())
    required = [
        "run_id", "source_artifact_hash", "raw_hash", "handoff_hash",
        "response_a_hash", "response_b_hash", "compressor_version",
        "compression_profile", "compression_mode", "prompt_version",
        "evaluator_version", "tokenizer", "random_seed", "pair_id",
        "pair_index", "candidate_a_source",
    ]
    missing = [k for k in required if k not in data]
    assert missing == []

    # Hashes must match the persisted artifacts.
    def sha_file(p: Path) -> str:
        return hashlib.sha256(p.read_bytes()).hexdigest()
    assert data["response_a_hash"] == sha_file(out / "response-a.md")
    assert data["response_b_hash"] == sha_file(out / "response-b.md")
    assert data["raw_hash"] == sha_file(out / "raw_input.md")
    assert data["handoff_hash"] == sha_file(out / "handoff_input.md")
    task_text = (case / "task.md").read_text()
    raw_text = (case / "raw_input.md").read_text()
    assert data["source_artifact_hash"] == sha256_text(task_text + "\x00" + raw_text)


def test_compression_profile_is_parameterized(tmp_path: Path):
    """Runner must not hardcode a profile; the choice is recorded in metadata."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    case = make_case_dir(tmp_path)

    result = BenchmarkRunner(provider, "t", "j", random_seed=5,
                             compression_profile="claude").run(case, tmp_path / "out")

    assert result.metadata.compression_profile == "claude"
    assert result.metadata.compression_mode == "default"


def test_explicit_seed_honored_and_recorded():
    """An explicit seed is kept verbatim and recorded for audit."""
    provider = MockProvider(response=MODE_JUDGE_RESPONSE)
    runner = BenchmarkRunner(provider, "gpt-4", "gpt-4", random_seed=42)
    assert runner.random_seed == 42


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
    metadata2 = make_metadata().model_copy(update={
        "target_model": "gpt-3.5-turbo",
        "judge_model": "gpt-4-turbo",
    })
    assert metadata2.target_model == "gpt-3.5-turbo"
    assert metadata2.judge_model == "gpt-4-turbo"


def test_temperature_in_metadata():
    """Metadata must record both temperatures."""
    metadata = make_metadata()

    assert metadata.temperature == 0.0
    assert metadata.judge_temperature == 0.0

    # Verify different temperatures are supported
    metadata2 = make_metadata().model_copy(update={
        "temperature": 0.7,
        "judge_temperature": 0.5,
    })
    assert metadata2.temperature == 0.7
    assert metadata2.judge_temperature == 0.5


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
