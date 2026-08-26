"""Benchmark runner for A/B testing."""

import hashlib
import json
import os
import re
from datetime import datetime
from pathlib import Path

from agent_handoff.benchmark.provenance import (
    compressor_version,
    evaluator_version,
    new_run_id,
    prompt_version,
    source_artifact_hash,
    text_sha256,
)
from agent_handoff.benchmark.schema import (
    BenchmarkMetadata,
    BenchmarkResult,
    JudgeScores,
    JudgeVerdict,
)
from agent_handoff.compressor import compress_content
from agent_handoff.config import get_profile
from agent_handoff.provider.base import LLMProvider
from agent_handoff.tokenizer import count_tokens, tokenizer_label

# Judge prompt template
JUDGE_SYSTEM_PROMPT = """You are an impartial evaluator comparing two candidates (A and B) who received different context but were given the same task.

Your job is to determine if the candidates have equivalent ability to complete the task based on their responses.

IMPORTANT:
- Do NOT assume which candidate received more context
- Do NOT penalize brevity if the response is accurate
- Focus on: Can this candidate reliably complete the task?
- Score each candidate independently on 1-5 scale

Output format (strict JSON):
{
  "scores_a": {
    "context_understanding": <1-5>,
    "fact_accuracy": <1-5>,
    "decision_preservation": <1-5>,
    "constraint_preservation": <1-5>,
    "next_action_quality": <1-5>,
    "completeness": <1-5>,
    "hallucination": <1-5>
  },
  "scores_b": {
    "context_understanding": <1-5>,
    "fact_accuracy": <1-5>,
    "decision_preservation": <1-5>,
    "constraint_preservation": <1-5>,
    "next_action_quality": <1-5>,
    "completeness": <1-5>,
    "hallucination": <1-5>
  },
  "preferred": "A" | "B" | "Tie",
  "reason": "<one paragraph explanation>",
  "decision_loss": "None" | "Minor" | "Major",
  "constraint_loss": "None" | "Minor" | "Major",
  "hallucination": "None" | "Minor" | "Major",
  "overall": "STRONG_PASS" | "PASS" | "NEED_OPTIMIZATION" | "FAIL"
}"""


def pair_base_bit(pair_id: str) -> bool:
    """Deterministic base bit for a counterbalanced pair.

    Derived from pair_id so every run of the pair shares it; odd pair_index
    flips the result, guaranteeing opposite assignments within a pair.
    """
    return int(hashlib.sha256(pair_id.encode("utf-8")).hexdigest()[0], 16) % 2 == 1


class BenchmarkRunner:
    """Run A/B benchmark experiments.

    Flow:
    1. Read raw_input.md and task.md
    2. Compress raw to get handoff (profile and mode are explicit parameters)
    3. Derive A/B assignment from a per-run unique seed, flipped by
       ``pair_index`` so that runs sharing a ``pair_id`` are counterbalanced
    4. Call target LLM for A and B
    5. Call judge LLM for blind evaluation
    6. Save all results with contract-v1 metadata (hashes + provenance)

    Security:
    - API keys never appear in output files
    - Only environment variable names are recorded
    """

    def __init__(
        self,
        provider: LLMProvider,
        target_model: str,
        judge_model: str,
        temperature: float = 0.0,
        judge_temperature: float = 0.0,
        random_seed: int | None = None,
        pair_id: str | None = None,
        pair_index: int = 0,
        compression_profile: str = "generic",
        compact: bool = False,
    ):
        self.provider = provider
        self.target_model = target_model
        self.judge_model = judge_model
        self.temperature = temperature
        self.judge_temperature = judge_temperature
        # Per-run unique seed by default; an explicit seed is honored only for
        # reproducibility debugging and is always recorded in metadata.
        self.random_seed = random_seed if random_seed is not None else int.from_bytes(
            os.urandom(4), 'big'
        )
        self.pair_id = pair_id if pair_id is not None else f"auto-{self.random_seed}"
        self.pair_index = pair_index
        self.compression_profile = compression_profile
        self.compact = compact

    def run(self, case_dir: Path, output_dir: Path) -> BenchmarkResult:
        """Run a benchmark experiment.

        Args:
            case_dir: Directory containing raw_input.md and task.md
            output_dir: Directory to save results

        Returns:
            BenchmarkResult with all data
        """
        # Read inputs
        raw_input = (case_dir / "raw_input.md").read_text()
        task = (case_dir / "task.md").read_text()

        # Compress to get handoff — profile and mode are explicit, recorded parameters
        profile = get_profile(self.compression_profile)
        handoff_input = compress_content(raw_input, profile, compact=self.compact)

        # Counterbalanced A/B assignment:
        # the base bit derives from pair_id (stable across every run of the
        # pair); odd pair_index flips it, so index 0 and index 1 of a pair are
        # GUARANTEED opposite assignments. The per-run unique seed is recorded
        # for audit but does not influence the assignment.
        base_bit = pair_base_bit(self.pair_id)
        a_is_raw = base_bit if self.pair_index % 2 == 0 else not base_bit

        if a_is_raw:
            context_a = raw_input
            context_b = handoff_input
        else:
            context_a = handoff_input
            context_b = raw_input

        # Build prompts
        prompt_template = """# Context

{context}

# Task

{task}"""

        prompt_a = prompt_template.format(context=context_a, task=task)
        prompt_b = prompt_template.format(context=context_b, task=task)

        # Call target LLM
        response_a = self.provider.generate(
            system_prompt="You are a helpful assistant. Complete the task based on the provided context.",
            user_prompt=prompt_a,
            model=self.target_model,
            temperature=self.temperature,
        )

        response_b = self.provider.generate(
            system_prompt="You are a helpful assistant. Complete the task based on the provided context.",
            user_prompt=prompt_b,
            model=self.target_model,
            temperature=self.temperature,
        )

        # Build judge input
        judge_input = f"""# Task

{task}

---

# Candidate A Response

{response_a.content}

---

# Candidate B Response

{response_b.content}

---

Compare the two candidates and evaluate their ability to complete the task.
Output your evaluation as JSON."""

        # Call judge LLM
        judge_response = self.provider.generate(
            system_prompt=JUDGE_SYSTEM_PROMPT,
            user_prompt=judge_input,
            model=self.judge_model,
            temperature=self.judge_temperature,
        )

        # Parse judge verdict
        verdict = self._parse_verdict(judge_response.content)

        # Build metadata (contract v1)
        timestamp = datetime.now().isoformat()
        metadata = BenchmarkMetadata(
            run_id=new_run_id(case_dir.name),
            timestamp=timestamp,
            case=case_dir.name,
            provider=self.provider.__class__.__name__,
            target_model=self.target_model,
            judge_model=self.judge_model,
            temperature=self.temperature,
            judge_temperature=self.judge_temperature,
            random_seed=self.random_seed,
            pair_id=self.pair_id,
            pair_index=self.pair_index,
            candidate_a_source="raw" if a_is_raw else "handoff",
            candidate_b_source="handoff" if a_is_raw else "raw",
            source_artifact_hash=source_artifact_hash(task, raw_input),
            raw_hash=text_sha256(raw_input),
            handoff_hash=text_sha256(handoff_input),
            response_a_hash=text_sha256(response_a.content),
            response_b_hash=text_sha256(response_b.content),
            compressor_version=compressor_version(),
            compression_profile=self.compression_profile,
            compression_mode="compact" if self.compact else "default",
            prompt_version=prompt_version(),
            evaluator_version=evaluator_version(),
            tokenizer=tokenizer_label(),
            raw_characters=len(raw_input),
            handoff_characters=len(handoff_input),
            raw_tokens=count_tokens(raw_input),
            handoff_tokens=count_tokens(handoff_input),
        )

        # Build result
        result = BenchmarkResult(
            metadata=metadata,
            raw_input=raw_input,
            handoff_input=handoff_input,
            task=task,
            response_a=response_a.content,
            response_b=response_b.content,
            judge_input=judge_input,
            judge_response=judge_response.content,
            verdict=verdict,
            a_is_raw=a_is_raw,
        )

        # Save results
        self._save_results(result, output_dir)

        return result

    def _parse_verdict(self, judge_response: str) -> JudgeVerdict:
        """Parse judge response into structured verdict."""
        # Try to extract JSON from response
        try:
            # Find JSON block
            json_match = re.search(r'\{[\s\S]*\}', judge_response)
            if json_match:
                data = json.loads(json_match.group())
                return JudgeVerdict(
                    preferred=data.get("preferred", "Tie"),
                    reason=data.get("reason", ""),
                    decision_loss=data.get("decision_loss", "Unknown"),
                    constraint_loss=data.get("constraint_loss", "Unknown"),
                    hallucination=data.get("hallucination", "Unknown"),
                    overall=data.get("overall", "NEED_OPTIMIZATION"),
                    scores_a=JudgeScores(**data.get("scores_a", {})),
                    scores_b=JudgeScores(**data.get("scores_b", {})),
                )
        except (json.JSONDecodeError, KeyError):
            pass

        # Fallback: return tie with low scores
        return JudgeVerdict(
            preferred="Tie",
            reason="Failed to parse judge response",
            decision_loss="Unknown",
            constraint_loss="Unknown",
            hallucination="Unknown",
            overall="NEED_OPTIMIZATION",
            scores_a=JudgeScores(
                context_understanding=3,
                fact_accuracy=3,
                decision_preservation=3,
                constraint_preservation=3,
                next_action_quality=3,
                completeness=3,
                hallucination=3,
            ),
            scores_b=JudgeScores(
                context_understanding=3,
                fact_accuracy=3,
                decision_preservation=3,
                constraint_preservation=3,
                next_action_quality=3,
                completeness=3,
                hallucination=3,
            ),
        )

    def _save_results(self, result: BenchmarkResult, output_dir: Path) -> None:
        """Save all benchmark results to directory."""
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save individual files
        (output_dir / "raw_input.md").write_text(result.raw_input)
        (output_dir / "handoff_input.md").write_text(result.handoff_input)
        (output_dir / "task.md").write_text(result.task)
        (output_dir / "response-a.md").write_text(result.response_a)
        (output_dir / "response-b.md").write_text(result.response_b)
        (output_dir / "judge-input.md").write_text(result.judge_input)
        (output_dir / "judge-response.md").write_text(result.judge_response)

        # Save metadata
        (output_dir / "metadata.json").write_text(
            result.metadata.model_dump_json(indent=2)
        )

        # Save full result as JSON
        (output_dir / "result.json").write_text(
            result.model_dump_json(indent=2)
        )

        # Generate report
        report = self._generate_report(result)
        (output_dir / "report.md").write_text(report)

    def _generate_report(self, result: BenchmarkResult) -> str:
        """Generate markdown report from result."""
        v = result.verdict
        m = result.metadata

        # Determine which candidate is which
        if result.a_is_raw:
            raw_label = "A"
            handoff_label = "B"
        else:
            raw_label = "B"
            handoff_label = "A"

        lines = [
            f"# Benchmark Report — {m.case}",
            "",
            "## Metadata",
            "",
            "| Field | Value |",
            "|-------|-------|",
            f"| Run ID | {m.run_id} |",
            f"| Timestamp | {m.timestamp} |",
            f"| Case | {m.case} |",
            f"| Target Model | {m.target_model} |",
            f"| Judge Model | {m.judge_model} |",
            f"| Provider | {m.provider} |",
            f"| Temperature | {m.temperature} (judge: {m.judge_temperature}) |",
            "",
            "## Input Metrics",
            "",
            "| Metric | Raw | Handoff |",
            "|--------|-----|---------|",
            f"| Characters | {m.raw_characters:,} | {m.handoff_characters:,} |",
            f"| Tokens ({m.tokenizer}) | {m.raw_tokens:,} | {m.handoff_tokens:,} |",
            f"| Delta | — | {m.handoff_tokens - m.raw_tokens:+,} tokens |",
            "",
            "## A/B Assignment",
            "",
            f"Candidate **{raw_label}** received **Raw** context.",
            f"Candidate **{handoff_label}** received **Handoff** context.",
            "",
            f"Random seed: `{m.random_seed}` | Pair: `{m.pair_id}` #{m.pair_index}",
            "",
            "## Provenance",
            "",
            "| Anchor | Value |",
            "|--------|-------|",
            f"| compressor_version | {m.compressor_version} |",
            f"| compression_profile | {m.compression_profile} |",
            f"| compression_mode | {m.compression_mode} |",
            f"| prompt_version | `{m.prompt_version}` |",
            f"| evaluator_version | `{m.evaluator_version}` |",
            f"| tokenizer | {m.tokenizer} |",
            f"| source_artifact_hash | `{m.source_artifact_hash[:16]}…` |",
            f"| raw_hash | `{m.raw_hash[:16]}…` |",
            f"| handoff_hash | `{m.handoff_hash[:16]}…` |",
            "",
            "## Judge Evaluation",
            "",
            "### Scores",
            "",
            "| Dimension | Candidate A | Candidate B |",
            "|-----------|-------------|-------------|",
            f"| Context Understanding | {v.scores_a.context_understanding}/5 | {v.scores_b.context_understanding}/5 |",
            f"| Fact Accuracy | {v.scores_a.fact_accuracy}/5 | {v.scores_b.fact_accuracy}/5 |",
            f"| Decision Preservation | {v.scores_a.decision_preservation}/5 | {v.scores_b.decision_preservation}/5 |",
            f"| Constraint Preservation | {v.scores_a.constraint_preservation}/5 | {v.scores_b.constraint_preservation}/5 |",
            f"| Next Action Quality | {v.scores_a.next_action_quality}/5 | {v.scores_b.next_action_quality}/5 |",
            f"| Completeness | {v.scores_a.completeness}/5 | {v.scores_b.completeness}/5 |",
            f"| Hallucination | {v.scores_a.hallucination}/5 | {v.scores_b.hallucination}/5 |",
            "",
            "### Verdict",
            "",
            f"**Preferred:** {v.preferred}",
            "",
            f"**Reason:** {v.reason}",
            "",
            f"**Decision Loss:** {v.decision_loss}",
            f"**Constraint Loss:** {v.constraint_loss}",
            f"**Hallucination:** {v.hallucination}",
            "",
            f"**Overall:** {v.overall}",
            "",
        ]

        return "\n".join(lines)
