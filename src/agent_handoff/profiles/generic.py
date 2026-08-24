"""Generic target profile — works with any AI agent."""

from agent_handoff.profiles.base import OutputFormat, Profile

GENERIC = Profile(
    name="generic",
    display_name="Generic",
    description="Minimal formatting, works with any AI agent",
    output_format=OutputFormat(
        use_markdown=True,
        use_headers=True,
        use_lists=True,
        use_code_blocks=True,
    ),
    preserve_code_blocks=True,
    preserve_links=True,
    preserve_file_paths=True,
    preserve_code_references=False,
    emphasis=["facts", "decisions", "constraints", "tasks"],
)
