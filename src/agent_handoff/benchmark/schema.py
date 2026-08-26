"""Benchmark schema definitions."""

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
    """Experiment metadata (contract v1).

    All hashes are full sha256 hex digests over UTF-8 bytes.
    ``source_artifact_hash`` covers the benchmark case source bundle:
    sha256(task.md text || "\\x00" || raw_input.md text).
    """

    # Identity
    run_id: str = Field(
        description="Unique run id (timestamp + case + random suffix)"
    )
    timestamp: str
    case: str
    provider: str

    # Models and sampling
    target_model: str
    judge_model: str
    temperature: float
    judge_temperature: float = Field(description="Temperature for judge model")

    # Randomization and counterbalancing
    random_seed: int = Field(
        description="Per-run unique seed; assignment derives from it"
    )
    pair_id: str = Field(description="Counterbalanced pair identifier")
    pair_index: int = Field(
        ge=0, description="Position within pair; assignment flips per index"
    )
    candidate_a_source: str = Field(description="Source for A: raw or handoff")
    candidate_b_source: str = Field(description="Source for B: raw or handoff")

    # Content hashes
    source_artifact_hash: str = Field(
        description="sha256(task.md || NUL || raw_input.md)"
    )
    raw_hash: str = Field(description="sha256 of raw context given to a candidate")
    handoff_hash: str = Field(description="sha256 of compressed handoff context")
    response_a_hash: str = Field(description="sha256 of candidate A response")
    response_b_hash: str = Field(description="sha256 of candidate B response")

    # Provenance versions
    compressor_version: str = Field(description="agent-handoff package version")
    compression_profile: str = Field(
        description="Target profile name passed to compressor"
    )
    compression_mode: str = Field(description="Compressor mode: default|compact")
    prompt_version: str = Field(description="Content hash of prompts/compress.md")
    evaluator_version: str = Field(
        description="Content hash of evaluator package source"
    )
    tokenizer: str = Field(description="Tokenizer identity used for token counts")

    # Size metrics
    raw_characters: int
    handoff_characters: int
    raw_tokens: int = Field(description="Token count of raw context under `tokenizer`")
    handoff_tokens: int = Field(
        description="Token count of handoff context under `tokenizer`"
    )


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
