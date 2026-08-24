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


def compress_content(content: str, profile: Profile, compact: bool = False) -> str:
    """Apply compression rules to content based on target profile.

    This is a rule-based compression engine for v0.1.
    Strategy: Preserve document structure, remove only obvious noise.

    Args:
        content: Input text to compress
        profile: Target AI agent profile
        compact: If True, minimize all whitespace for maximum token savings
    """
    lines = content.split("\n")
    cleaned_lines = _remove_terminal_formatting(lines)
    compressed_lines: list[str] = []
    in_code_block = False

    for line in cleaned_lines:
        stripped = line.strip()

        # Track code blocks - preserve formatting inside
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            compressed_lines.append(line)
            continue

        # Inside code blocks - check for tool banners
        if in_code_block:
            # Remove Claude Code / tool banners even inside code blocks
            if _is_tool_banner(stripped):
                continue
            # In compact mode, remove blank lines inside code blocks too
            if compact and not stripped:
                continue
            # In compact mode, collapse whitespace inside code blocks
            if compact and stripped:
                compressed_lines.append(" ".join(stripped.split()))
            else:
                compressed_lines.append(line)
            continue

        # Skip obvious noise patterns
        if _is_noise(stripped):
            continue

        # Handle blank lines
        if not stripped:
            if compact:
                # In compact mode, skip ALL blank lines (including markdown separators)
                continue
            else:
                # In normal mode, keep one blank line as separator
                if compressed_lines and compressed_lines[-1] != "":
                    compressed_lines.append("")
            continue

        # In compact mode, collapse multiple spaces
        if compact:
            # Keep markdown structure intact
            if stripped.startswith("#") or stripped.startswith("- ") or stripped.startswith("* ") or stripped.startswith("```"):
                compressed_lines.append(line)
            else:
                # Collapse all whitespace to single space
                compressed_lines.append(" ".join(stripped.split()))
        else:
            compressed_lines.append(line)

    # Remove trailing blank lines
    result = "\n".join(compressed_lines).strip() + "\n"

    # Remove empty code blocks (``` immediately followed by ```)
    import re
    result = re.sub(r'```\s*```', '', result)

    if compact:
        # In compact mode, remove ALL blank lines
        result = re.sub(r'\n\s*\n', '\n', result)
    else:
        # Clean up multiple blank lines left behind
        result = re.sub(r'\n{3,}', '\n\n', result)

    return result


def _is_tool_banner(line: str) -> bool:
    """Check if line is a CLI tool banner (Claude Code, Copilot, etc.)."""
    stripped = line.strip()
    if not stripped:
        return False

    # Box drawing corners that form banner borders
    if "╭" in stripped or "╰" in stripped or "╮" in stripped or "╯" in stripped:
        return True

    # Lines that start and end with vertical bar (banner content)
    if stripped.startswith("│") and stripped.endswith("│"):
        return True

    # Lines that are primarily box drawing chars (banner borders)
    box_chars = set('│┃║─━═')
    non_box = [c for c in stripped if c not in box_chars and not c.isspace()]
    # If most chars are box drawing, it's a banner border
    if len(non_box) < len(stripped) * 0.3:
        return True

    # Tool name patterns
    if "Claude Code" in stripped:
        return True
    if "GitHub Copilot" in stripped:
        return True

    return False


def _is_noise(line: str) -> bool:
    """Check if a line is obvious noise to remove."""
    lower = line.lower().strip()
    stripped = line.strip()

    # Skip empty lines
    if not stripped:
        return False

    # Conversational filler (English)
    noise_patterns_en = [
        "let me explain",
        "here's what i found",
        "i hope this helps",
        "let me know if",
        "feel free to ask",
        "happy to help",
        "glad to assist",
        "as an ai",
        "as a language model",
        "i'm an ai",
    ]
    if any(pattern in lower for pattern in noise_patterns_en):
        return True

    # Conversational filler (Chinese)
    noise_patterns_zh = [
        "好的，我来帮你",
        "首先，让我",
        "接下来是",
        "太好了！",
        "现在让我",
        "如果你想让我",
        "希望这个实现对你有帮助",
        "如果有什么问题，随时问我",
        "很高兴",
        "希望对你有帮助",
        "如有问题",
        "请随时",
    ]
    if any(pattern in stripped for pattern in noise_patterns_zh):
        return True

    # Greetings and sign-offs
    if lower in ["hello", "hi", "hey", "thanks", "thank you", "bye", "goodbye",
                  "你好", "谢谢", "再见", "好的", "收到"]:
        return True

    # Decorative separators
    if all(c in '-=*─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬ ' for c in stripped):
        return True

    # Claude Code / tool banners (inside code blocks)
    if "╭" in stripped or "╰" in stripped:
        return True
    if "Claude Code" in stripped and "Anthropic" in stripped:
        return True

    return False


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
    """Extract concrete facts, metrics, and data points."""
    facts: list[str] = []
    box_chars = set('─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬')
    for line in lines:
        # Skip box drawing, code blocks, empty lines
        if any(c in box_chars for c in line) or line.strip().startswith("```"):
            continue
        stripped = line.strip().lstrip("- *").strip()
        if not stripped or len(stripped) < 5:
            continue
        lower = stripped.lower()
        # Match metrics, numbers, percentages
        if any(kw in lower for kw in ["%", "万", "千", "元", "¥", "usd", "users", "metric", "kpi", "目标", "实际", "达成"]):
            facts.append(stripped)
        # Match data points with colons (key: value format)
        elif ":" in stripped and len(stripped) < 100:
            facts.append(stripped)
        # Match lines with numbers that look like data
        elif any(char.isdigit() for char in stripped) and len(stripped) < 80:
            facts.append(stripped)
    return facts[:20]  # Limit to top 20 facts


def _extract_decisions(lines: list[str]) -> list[str]:
    """Extract decision statements and recommendations."""
    decisions: list[str] = []
    box_chars = set('─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬')
    for line in lines:
        if any(c in box_chars for c in line):
            continue
        stripped = line.strip().lstrip("- *").strip()
        if not stripped or len(stripped) < 5:
            continue
        lower = stripped.lower()
        # English keywords
        if any(kw in lower for kw in ["we decided", "chose", "selected", "decision:", "chosen", "recommend", "建议", "决定", "选择", "策略"]):
            decisions.append(stripped)
        elif lower.startswith("decision") or lower.startswith("建议"):
            decisions.append(stripped)
    return decisions[:10]


def _extract_current_state(lines: list[str]) -> str:
    """Extract current state, status, and progress information."""
    box_chars = set('─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬')
    state_parts: list[str] = []
    for line in lines:
        if any(c in box_chars for c in line) or line.strip().startswith("```"):
            continue
        stripped = line.strip().lstrip("- *").strip()
        if not stripped or len(stripped) < 5:
            continue
        lower = stripped.lower()
        # Match status/progress keywords
        if any(kw in lower for kw in ["currently", "now", "status", "progress", "implemented", "completed", "done", "当前", "现状", "阶段", "完成"]):
            state_parts.append(stripped)
    return " ".join(state_parts[:5]) if state_parts else ""


def _extract_open_questions(lines: list[str]) -> list[str]:
    """Extract unresolved questions, risks, and unknowns."""
    questions: list[str] = []
    box_chars = set('─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬')
    for line in lines:
        if any(c in box_chars for c in line):
            continue
        stripped = line.strip().lstrip("- *").strip()
        if not stripped or len(stripped) < 5:
            continue
        lower = stripped.lower()
        # Match questions and unknowns
        if "?" in stripped or any(kw in lower for kw in ["unknown", "unclear", "question", "tbd", "todo", "need to decide", "风险", "问题", "待定"]):
            questions.append(stripped)
    return questions[:10]


def _extract_tasks(lines: list[str]) -> list[str]:
    """Extract task/action items and TODOs."""
    tasks: list[str] = []
    box_chars = set('─━│┃┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬')
    for line in lines:
        if any(c in box_chars for c in line):
            continue
        stripped = line.strip()
        if not stripped or len(stripped) < 5:
            continue
        # Match checkbox format
        if stripped.startswith("- [ ]") or stripped.startswith("- [x]"):
            tasks.append(stripped.lstrip("- [ ]").strip())
        elif stripped.startswith("- "):
            lower = stripped.lower()
            # Match action keywords
            if any(kw in lower for kw in ["todo", "need to", "must", "should", "action:", "需要", "必须", "下一步"]):
                tasks.append(stripped[2:].strip())
    return tasks[:10]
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
