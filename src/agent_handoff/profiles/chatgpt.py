"""ChatGPT target profile — capability-oriented."""

from agent_handoff.profiles.base import OutputFormat, Profile

CHATGPT = Profile(
    name="chatgpt",
    display_name="ChatGPT",
    description="Prefers concise, structured input with clear context boundaries",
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
    preserve_code_references=False,
    emphasis=["facts", "decisions", "constraints", "tasks"],
)
