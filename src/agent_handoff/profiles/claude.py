"""Claude target profile — capability-oriented."""

from agent_handoff.profiles.base import OutputFormat, Profile

CLAUDE = Profile(
    name="claude",
    display_name="Claude",
    description="Values structured reasoning, explicit constraints, and detailed technical references",
    output_format=OutputFormat(
        use_markdown=True,
        use_headers=True,
        use_lists=True,
        use_code_blocks=True,
        max_line_length=None,
    ),
    preserve_code_blocks=True,
    preserve_links=True,
    preserve_file_paths=True,
    preserve_code_references=True,
    emphasis=["facts", "decisions", "constraints", "tasks", "unresolved_questions"],
)
