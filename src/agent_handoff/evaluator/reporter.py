"""Markdown report generator for evaluation results."""

from agent_handoff.evaluator.schema import EvaluationResult


def generate_report(result: EvaluationResult) -> str:
    """Generate a markdown evaluation report.

    Args:
        result: EvaluationResult to report on

    Returns:
        Markdown formatted report
    """
    lines = [
        f"# Handoff Evaluation Report — {result.case_name}",
        "",
        "## Metrics",
        "",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Raw size | {result.raw_size:,} chars |",
        f"| Handoff size | {result.handoff_size:,} chars |",
        f"| Compression | {result.compression_ratio:.1%} |",
        f"| Preservation score | {result.preservation_score:.1%} |",
        "",
    ]

    # Preservation details
    p = result.preservation
    lines.extend([
        "## Preservation Score",
        "",
        "| Category | Found | Total | Ratio |",
        "|----------|-------|-------|-------|",
        f"| Facts | {p.facts_found} | {p.facts_total} | {_ratio(p.facts_found, p.facts_total)} |",
        f"| Decisions | {p.decisions_found} | {p.decisions_total} | {_ratio(p.decisions_found, p.decisions_total)} |",
        f"| Tasks | {p.tasks_found} | {p.tasks_total} | {_ratio(p.tasks_found, p.tasks_total)} |",
        f"| Code refs | {p.code_refs_found} | {p.code_refs_total} | {_ratio(p.code_refs_found, p.code_refs_total)} |",
        "",
    ])

    # Quality scores if available
    if result.quality:
        q = result.quality
        lines.extend([
            "## Quality Scores",
            "",
            "| Dimension | Score |",
            "|-----------|-------|",
            f"| Context understanding | {q.context_understanding}/5 |",
            f"| Fact accuracy | {q.fact_accuracy}/5 |",
            f"| Decision preservation | {q.decision_preservation}/5 |",
            f"| Next action quality | {q.next_action_quality}/5 |",
            f"| Completeness | {q.completeness}/5 |",
            f"| Cognitive load | {q.cognitive_load}/5 |",
            f"| Hallucination | {q.hallucination}/5 |",
            "",
        ])

    # Missing information
    if result.missing_information:
        lines.extend([
            "## Missing Information",
            "",
        ])
        for item in result.missing_information:
            lines.append(f"- {item}")
        lines.append("")

    # Improvements
    if result.improvements:
        lines.extend([
            "## Improvements",
            "",
        ])
        for item in result.improvements:
            lines.append(f"- {item}")
        lines.append("")

    # Verdict
    verdict_emoji = {
        "STRONG PASS": "✅",
        "PASS": "✅",
        "NEED REVIEW": "⚠️",
        "FAIL": "❌",
    }
    emoji = verdict_emoji.get(result.verdict, "")

    lines.extend([
        "## Verdict",
        "",
        f"**{emoji} {result.verdict}**",
        "",
        result.verdict_reason,
        "",
    ])

    return "\n".join(lines)


def _ratio(found: int, total: int) -> str:
    """Format ratio as percentage."""
    if total == 0:
        return "N/A"
    return f"{found / total:.0%}"
