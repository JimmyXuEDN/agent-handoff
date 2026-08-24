"""Deterministic evaluator for agent-handoff compression quality."""

import re

from agent_handoff.evaluator.schema import (
    EvaluationResult,
    PreservationMetrics,
    QualityScores,
)


def evaluate(
    raw: str,
    handoff: str,
    case_name: str = "unnamed",
    quality: QualityScores | None = None,
    missing: list[str] | None = None,
    improvements: list[str] | None = None,
) -> EvaluationResult:
    """Evaluate handoff compression quality deterministically.

    Args:
        raw: Original input text
        handoff: Compressed handoff output
        case_name: Name of the benchmark case
        quality: Optional human/LLM quality scores
        missing: Optional list of missing information
        improvements: Optional list of improvements

    Returns:
        EvaluationResult with metrics and verdict
    """
    # Calculate sizes
    raw_size = len(raw)
    handoff_size = len(handoff)
    compression_ratio = 1 - (handoff_size / raw_size) if raw_size > 0 else 0

    # Extract and compare preservation metrics
    preservation = _measure_preservation(raw, handoff)

    # Determine verdict
    verdict, reason = _determine_verdict(preservation, compression_ratio, quality)

    return EvaluationResult(
        case_name=case_name,
        raw_size=raw_size,
        handoff_size=handoff_size,
        compression_ratio=compression_ratio,
        preservation=preservation,
        quality=quality,
        missing_information=missing or [],
        improvements=improvements or [],
        verdict=verdict,
        verdict_reason=reason,
    )


def _measure_preservation(raw: str, handoff: str) -> PreservationMetrics:
    """Measure what information was preserved."""
    # Extract facts (lines with numbers, percentages, data points)
    raw_facts = _extract_facts(raw)
    handoff_facts = _extract_facts(handoff)

    # Extract decisions
    raw_decisions = _extract_decisions(raw)
    handoff_decisions = _extract_decisions(handoff)

    # Extract tasks
    raw_tasks = _extract_tasks(raw)
    handoff_tasks = _extract_tasks(handoff)

    # Extract code references
    raw_refs = _extract_code_refs(raw)
    handoff_refs = _extract_code_refs(handoff)

    # Count preserved items
    facts_found = _count_preserved(raw_facts, handoff_facts)
    decisions_found = _count_preserved(raw_decisions, handoff_decisions)
    tasks_found = _count_preserved(raw_tasks, handoff_tasks)
    code_refs_found = _count_preserved(raw_refs, handoff_refs)

    return PreservationMetrics(
        facts_found=facts_found,
        facts_total=len(raw_facts),
        decisions_found=decisions_found,
        decisions_total=len(raw_decisions),
        tasks_found=tasks_found,
        tasks_total=len(raw_tasks),
        code_refs_found=code_refs_found,
        code_refs_total=len(raw_refs),
    )


def _extract_facts(text: str) -> list[str]:
    """Extract factual statements (lines with data points)."""
    facts = []
    for line in text.split("\n"):
        stripped = line.strip().lstrip("- *").strip()
        if not stripped or len(stripped) < 5:
            continue
        # Match lines with numbers, percentages, or key-value patterns
        if re.search(r'\d+', stripped) or ":" in stripped or "%" in stripped:
            facts.append(stripped.lower())
    return facts


def _extract_decisions(text: str) -> list[str]:
    """Extract decision statements."""
    decisions = []
    decision_keywords = [
        "decided", "chose", "selected", "decision", "chosen",
        "recommend", "建议", "决定", "选择", "策略",
    ]
    for line in text.split("\n"):
        stripped = line.strip().lstrip("- *").strip()
        if not stripped or len(stripped) < 5:
            continue
        lower = stripped.lower()
        if any(kw in lower for kw in decision_keywords):
            decisions.append(stripped.lower())
    return decisions


def _extract_tasks(text: str) -> list[str]:
    """Extract task items."""
    tasks = []
    for line in text.split("\n"):
        stripped = line.strip()
        # Checkbox format
        if stripped.startswith("- [ ]") or stripped.startswith("- [x]"):
            tasks.append(stripped.lstrip("- [ ]").strip().lower())
        # Numbered list with action keywords
        elif re.match(r'^\d+\.', stripped):
            lower = stripped.lower()
            if any(kw in lower for kw in ["implement", "fix", "add", "create", "需要", "实现"]):
                tasks.append(stripped.lower())
    return tasks


def _extract_code_refs(text: str) -> list[str]:
    """Extract code references (file paths, function names)."""
    refs = []
    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        # File paths
        if re.search(r'[a-zA-Z_]+\.(py|js|ts|go|rs|java)', stripped):
            matches = re.findall(r'[\w/]+\.(py|js|ts|go|rs|java)', stripped)
            refs.extend(matches)
        # Backtick references
        backtick_refs = re.findall(r'`([^`]+)`', stripped)
        refs.extend([r.lower() for r in backtick_refs if len(r) < 100])
    return list(set(refs))


def _count_preserved(raw_items: list[str], handoff_items: list[str]) -> int:
    """Count how many raw items appear in handoff."""
    handoff_text = " ".join(handoff_items)
    count = 0
    for item in raw_items:
        # Check if key parts of the item appear in handoff
        # Use first 20 chars as signature
        signature = item[:20].strip()
        if signature and signature in handoff_text:
            count += 1
    return count


def _determine_verdict(
    preservation: PreservationMetrics,
    compression_ratio: float,
    quality: QualityScores | None,
) -> tuple[str, str]:
    """Determine evaluation verdict."""
    # Calculate preservation score
    total = preservation.facts_total + preservation.decisions_total + preservation.tasks_total + preservation.code_refs_total
    found = preservation.facts_found + preservation.decisions_found + preservation.tasks_found + preservation.code_refs_found
    score = found / total if total > 0 else 1.0

    # Check for critical failures
    if preservation.decisions_total > 0:
        decision_ratio = preservation.decisions_found / preservation.decisions_total
        if decision_ratio < 0.5:
            return "FAIL", f"Lost >50% decisions ({preservation.decisions_found}/{preservation.decisions_total})"

    if preservation.facts_total > 0:
        fact_ratio = preservation.facts_found / preservation.facts_total
        if fact_ratio < 0.3:
            return "FAIL", f"Lost >70% facts ({preservation.facts_found}/{preservation.facts_total})"

    # Check quality scores if available
    if quality:
        if quality.decision_preservation <= 2:
            return "FAIL", "Decision preservation score too low"
        if quality.hallucination <= 2:
            return "NEED REVIEW", "High hallucination risk"

    # Determine PASS vs STRONG PASS
    if score >= 0.8 and compression_ratio >= 0.3:
        return "STRONG PASS", f"High preservation ({score:.0%}) with {compression_ratio:.0%} compression"
    elif score >= 0.6:
        return "PASS", f"Acceptable preservation ({score:.0%})"
    else:
        return "NEED REVIEW", f"Low preservation score ({score:.0%})"
