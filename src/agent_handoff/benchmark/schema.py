"""Benchmark schema definitions."""

from datetime import datetime
from pydantic import BaseModel, Field


class JudgeScores(BaseModel):
    """Judge evaluation scores (1-5 scale)."""

    context_understanding: int = Field(ge=1, le=5)
    fact_accuracy: int = Field(ge=1, le=5)
    decision_preservation: int = Field(ge=1, le=5)
    constraint_preservation: int = Field(ge=1, le=5)
    next_action_quality: int = Field(ge=1, le=5)
    completeness: int = Field(ge=1, le=5)
    hallucination: int = Field(ge=1, le=5)


class JudgeVerdict(BaseModel):
    """Judge final verdict."""

    preferred: str = Field(description="A / B / Tie")
    reason: str
    decision_loss: str = Field(description="None / Minor / Major")
    constraint_loss: str = Field(description="None / Minor / Major")
    hallucination: str = Field(description="None / Minor / Major")
    overall: str = Field(description="STRONG_PASS / PASS / NEED_OPTIMIZATION / FAIL")
    scores_a: JudgeScores
    scores_b: JudgeScores


class BenchmarkMetadata(BaseModel):
    """Experiment metadata."""

    timestamp: str
    case: str
    target_model: str
    judge_model: str
    raw_characters: int
    handoff_characters: int
    raw_estimated_tokens: int
    handoff_estimated_tokens: int
    provider: str
    temperature: float
    judge_temperature: float = Field(description="Temperature for judge model")
    random_seed: int = Field(description="Random seed for reproducibility")
    candidate_a_source: str = Field(description="Source for candidate A: raw or handoff")
    candidate_b_source: str = Field(description="Source for candidate B: raw or handoff")


class BenchmarkResult(BaseModel):
    """Complete benchmark result."""

    metadata: BenchmarkMetadata
    raw_input: str
    handoff_input: str
    task: str
    response_a: str
    response_b: str
    judge_input: str
    judge_response: str
    verdict: JudgeVerdict
    a_is_raw: bool = Field(description="Whether candidate A is the raw context")
