"""Evaluation schema for agent-handoff benchmark."""

from pydantic import BaseModel, Field


class QualityScores(BaseModel):
    """Quality scores for evaluation (1-5 scale)."""

    context_understanding: int = Field(ge=1, le=5, description="Does the AI grasp the situation?")
    fact_accuracy: int = Field(ge=1, le=5, description="Are facts preserved correctly?")
    decision_preservation: int = Field(ge=1, le=5, description="Are decisions retained?")
    next_action_quality: int = Field(ge=1, le=5, description="Are recommendations actionable?")
    completeness: int = Field(ge=1, le=5, description="Is anything important missing?")
    cognitive_load: int = Field(ge=1, le=5, description="Is the response focused?")
    hallucination: int = Field(ge=1, le=5, description="Did the AI invent missing info? (5=no fabrication)")


class PreservationMetrics(BaseModel):
    """Deterministic preservation metrics."""

    facts_found: int = Field(description="Number of facts preserved")
    facts_total: int = Field(description="Total facts in raw input")
    decisions_found: int = Field(description="Number of decisions preserved")
    decisions_total: int = Field(description="Total decisions in raw input")
    tasks_found: int = Field(description="Number of tasks preserved")
    tasks_total: int = Field(description="Total tasks in raw input")
    code_refs_found: int = Field(description="Number of code references preserved")
    code_refs_total: int = Field(description="Total code references in raw input")


class EvaluationResult(BaseModel):
    """Complete evaluation result for a benchmark case."""

    # Case metadata
    case_name: str = Field(description="Benchmark case name")
    raw_size: int = Field(description="Raw input character count")
    handoff_size: int = Field(description="Handoff output character count")
    compression_ratio: float = Field(description="Compression ratio (0-1)")

    # Deterministic metrics
    preservation: PreservationMetrics

    # Quality scores (human or LLM evaluated)
    quality: QualityScores | None = Field(default=None, description="Quality scores if available")

    # Qualitative
    missing_information: list[str] = Field(default_factory=list, description="What was lost")
    improvements: list[str] = Field(default_factory=list, description="What became better")

    # Verdict
    verdict: str = Field(description="PASS / NEED REVIEW / FAIL")
    verdict_reason: str = Field(description="Explanation of verdict")

    @property
    def preservation_score(self) -> float:
        """Overall preservation score (0-1)."""
        p = self.preservation
        total = p.facts_total + p.decisions_total + p.tasks_total + p.code_refs_total
        found = p.facts_found + p.decisions_found + p.tasks_found + p.code_refs_found
        return found / total if total > 0 else 1.0
