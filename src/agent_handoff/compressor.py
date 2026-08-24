"""Core compression engine — transforms verbose output into compact context."""

from pathlib import Path

from agent_handoff.config import get_profile
from agent_handoff.profiles import Profile

PROMPT_DIR = Path(__file__).parent.parent.parent / "prompts"


def load_prompt() -> str:
    """Load the compression instruction from prompts/compress.md."""
    prompt_path = PROMPT_DIR / "compress.md"
    if not prompt_path.exists():
        raise FileNotFoundError(f"Compression prompt not found: {prompt_path}")
    return prompt_path.read_text()


def count_tokens_approx(text: str) -> int:
    """Approximate token count (words * 1.3 rough heuristic)."""
    return int(len(text.split()) * 1.3)


def compress_content(content: str, profile: Profile) -> str:
    """Apply compression rules to content based on target profile.

    This is a rule-based compression engine for v0.1.
    Future versions may use LLM-based compression.
    """
    lines = content.split("\n")
    cleaned_lines = _remove_terminal_formatting(lines)
    compressed_lines: list[str] = []
    seen: set[str] = set()

    # Section 1: Objective
    objective = _extract_objective(cleaned_lines)
    if objective:
        compressed_lines.append(_section("Objective", profile))
        compressed_lines.append(f"{objective}\n")

    # Section 2: Context Summary
    compressed_lines.append(_section("Context Summary", profile))
    summary = _extract_summary(cleaned_lines)
    compressed_lines.append(f"{summary}\n")

    # Section 3: Key Facts
    facts = _extract_facts(cleaned_lines)
    if facts:
        compressed_lines.append(_section("Key Facts", profile))
        for f in facts:
            if f not in seen:
                compressed_lines.append(_list_item(f, profile))
                seen.add(f)
        compressed_lines.append("")

    # Section 4: Key Decisions
    decisions = _extract_decisions(cleaned_lines)
    if decisions:
        compressed_lines.append(_section("Key Decisions", profile))
        for d in decisions:
            if d not in seen:
                compressed_lines.append(_list_item(d, profile))
                seen.add(d)
        compressed_lines.append("")

    # Section 5: Current State
    current_state = _extract_current_state(cleaned_lines)
    if current_state:
        compressed_lines.append(_section("Current State", profile))
        compressed_lines.append(f"{current_state}\n")

    # Section 6: Technical Details
    tech_refs = _extract_tech_references(cleaned_lines, profile)
    code_blocks = _extract_code_blocks(cleaned_lines)
    if tech_refs or code_blocks:
        compressed_lines.append(_section("Technical Details", profile))
        for ref in tech_refs:
            if ref not in seen:
                compressed_lines.append(_list_item(ref, profile))
                seen.add(ref)
        if code_blocks and profile.preserve_code_blocks:
            for block in code_blocks:
                compressed_lines.append(block)
                compressed_lines.append("")

    # Section 7: Open Items
    tasks = _extract_tasks(cleaned_lines)
    open_questions = _extract_open_questions(cleaned_lines)
    if tasks or open_questions:
        compressed_lines.append(_section("Open Items", profile))
        for t in tasks:
            if t not in seen:
                compressed_lines.append(_list_item(t, profile))
                seen.add(t)
        for q in open_questions:
            if q not in seen:
                compressed_lines.append(_list_item(q, profile))
                seen.add(q)
        compressed_lines.append("")

    # Section 8: Constraints
    constraints = _extract_constraints(cleaned_lines)
    if constraints:
        compressed_lines.append(_section("Constraints & Requirements", profile))
        for c in constraints:
            if c not in seen:
                compressed_lines.append(_list_item(c, profile))
                seen.add(c)
        compressed_lines.append("")

    return "\n".join(compressed_lines).strip() + "\n"


def _remove_terminal_formatting(lines: list[str]) -> list[str]:
    """Remove terminal formatting artifacts like box drawing and ANSI codes."""
    cleaned: list[str] = []
    in_code_block = False
    box_chars = set('─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬')

    for line in lines:
        # Track code blocks - preserve content inside them
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
            cleaned.append(line)
            continue

        # Don't modify content inside code blocks
        if in_code_block:
            cleaned.append(line)
            continue

        # Remove ANSI escape codes
        import re
        line = re.sub(r'\x1b\[[0-9;]*m', '', line)

        # Check if line contains box drawing characters
        has_box = any(c in box_chars for c in line)

        # Skip lines that are entirely box drawing characters
        if has_box and _is_box_drawing(line):
            continue

        # Remove box drawing characters from lines that contain them
        if has_box:
            cleaned_line = ''.join(c for c in line if c not in box_chars)
            # Collapse multiple spaces
            cleaned_line = ' '.join(cleaned_line.split())
            if cleaned_line.strip():
                cleaned.append(cleaned_line)
            continue

        cleaned.append(line)
    return cleaned


def _is_box_drawing(line: str) -> bool:
    """Check if line is primarily box drawing characters."""
    stripped = line.strip()
    if not stripped:
        return False
    box_chars = set('─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬')
    non_box = [c for c in stripped if c not in box_chars and not c.isspace()]
    return len(non_box) == 0


def _section(title: str, profile: Profile) -> str:
    """Format a section header based on profile."""
    if profile.output_format.use_headers:
        return f"## {title}\n"
    return f"**{title}**\n"


def _list_item(text: str, profile: Profile) -> str:
    """Format a list item based on profile."""
    if profile.output_format.use_lists:
        return f"- {text}"
    return text


def _extract_objective(lines: list[str]) -> str:
    """Extract the main objective/task from input."""
    box_chars = set('─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬')
    for i, line in enumerate(lines):
        # Skip lines with box drawing characters
        if any(c in box_chars for c in line):
            continue
        lower = line.lower().strip()
        if any(kw in lower for kw in ["please", "task:", "goal:", "objective:", "do this"]):
            clean = line.strip().lstrip("#").strip()
            if len(clean) > 10:
                return clean
    return ""


def _extract_summary(lines: list[str]) -> str:
    """Extract a brief summary of what the input is about."""
    box_chars = set('─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬')
    meaningful: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        # Skip lines with box drawing characters
        if any(c in box_chars for c in stripped):
            continue
        if stripped.startswith("#"):
            stripped = stripped.lstrip("#").strip()
        if stripped and len(stripped) > 5 and not stripped.startswith("```"):
            meaningful.append(stripped)
        if len(meaningful) >= 3:
            break
    return " ".join(meaningful[:3]) if meaningful else "Context provided."


def _extract_facts(lines: list[str]) -> list[str]:
    """Extract concrete facts and information."""
    facts: list[str] = []
    for line in lines:
        stripped = line.strip().lstrip("- *").strip()
        lower = stripped.lower()
        # Configuration, versions, data points
        if any(kw in lower for kw in ["version", "config", "setting", "parameter", "value"]):
            facts.append(stripped)
        # Concrete technical facts
        elif any(kw in lower for kw in ["uses", "requires", "depends on", "based on", "built with"]):
            facts.append(stripped)
    return facts


def _extract_decisions(lines: list[str]) -> list[str]:
    """Extract decision statements."""
    decisions: list[str] = []
    for line in lines:
        stripped = line.strip().lstrip("- *").strip()
        lower = stripped.lower()
        if any(kw in lower for kw in ["we decided", "chose", "selected", "decision:", "chosen"]):
            decisions.append(stripped)
        elif lower.startswith("decision"):
            decisions.append(stripped)
    return decisions


def _extract_current_state(lines: list[str]) -> str:
    """Extract current state or progress information."""
    box_chars = set('─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬')
    state_parts: list[str] = []
    for line in lines:
        # Skip lines with box drawing characters
        if any(c in box_chars for c in line):
            continue
        stripped = line.strip().lstrip("- *").strip()
        lower = stripped.lower()
        if any(kw in lower for kw in ["currently", "now", "status", "progress", "implemented", "completed", "done"]):
            state_parts.append(stripped)
    return " ".join(state_parts) if state_parts else ""


def _extract_open_questions(lines: list[str]) -> list[str]:
    """Extract unresolved questions or unknowns."""
    questions: list[str] = []
    for line in lines:
        stripped = line.strip().lstrip("- *").strip()
        lower = stripped.lower()
        if "?" in stripped or any(kw in lower for kw in ["unknown", "unclear", "question", "tbd", "todo", "need to decide"]):
            questions.append(stripped)
    return questions


def _extract_tasks(lines: list[str]) -> list[str]:
    """Extract task/action items."""
    tasks: list[str] = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("- [ ]") or stripped.startswith("- [x]"):
            tasks.append(stripped.lstrip("- [ ]").strip())
        elif stripped.startswith("- "):
            lower = stripped.lower()
            if any(kw in lower for kw in ["todo", "need to", "must", "should", "action:"]):
                tasks.append(stripped[2:].strip())
    return tasks


def _extract_tech_references(lines: list[str], profile: Profile) -> list[str]:
    """Extract file paths, function names, and technical references."""
    refs: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("```"):
            continue

        if profile.preserve_file_paths and ("/" in stripped or ".py" in stripped or ".js" in stripped):
            parts = stripped.split()
            for part in parts:
                if "/" in part or (part.endswith(".py") or part.endswith(".js")):
                    clean = part.strip("`,()[]")
                    if clean and clean not in refs:
                        refs.append(clean)

        if profile.preserve_code_references:
            if "`" in stripped:
                import re
                code_refs = re.findall(r"`([^`]+)`", stripped)
                for ref in code_refs:
                    if ref not in refs and len(ref) < 100:
                        refs.append(ref)

    return refs


def _extract_code_blocks(lines: list[str]) -> list[str]:
    """Extract fenced code blocks."""
    blocks: list[str] = []
    current_block: list[str] = []
    in_block = False

    for line in lines:
        if line.strip().startswith("```"):
            if in_block:
                current_block.append(line)
                blocks.append("\n".join(current_block))
                current_block = []
                in_block = False
            else:
                in_block = True
                current_block = [line]
        elif in_block:
            current_block.append(line)

    return blocks


def _extract_constraints(lines: list[str]) -> list[str]:
    """Extract constraint statements."""
    constraints: list[str] = []
    for line in lines:
        stripped = line.strip().lstrip("- *").strip()
        lower = stripped.lower()
        if any(kw in lower for kw in ["must not", "cannot", "do not", "constraint:", "limitation"]):
            constraints.append(stripped)
    return constraints
