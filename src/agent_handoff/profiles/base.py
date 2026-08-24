"""Base profile schema for target AI agents."""

from pydantic import BaseModel, Field


class OutputFormat(BaseModel):
    """How the compressed output should be formatted for this target."""

    use_markdown: bool = Field(description="Use markdown formatting")
    use_headers: bool = Field(default=True, description="Use markdown headers for structure")
    use_lists: bool = Field(default=True, description="Use bullet/numbered lists")
    use_code_blocks: bool = Field(default=True, description="Use fenced code blocks")
    max_line_length: int | None = Field(default=None, description="Max line length (None = no limit)")


class Profile(BaseModel):
    """Target AI agent profile defining how to optimize context for that agent."""

    name: str = Field(description="Target agent identifier")
    display_name: str = Field(description="Human-readable name")
    description: str = Field(description="What this target is optimized for")

    # Formatting preferences
    output_format: OutputFormat = Field(description="Output formatting rules")

    # Compression behavior
    preserve_code_blocks: bool = Field(default=True, description="Keep code blocks intact")
    preserve_links: bool = Field(default=True, description="Keep URLs and references")
    preserve_file_paths: bool = Field(default=True, description="Keep file paths intact")
    preserve_code_references: bool = Field(
        default=False,
        description="Keep code references (file:line, function names, class names)",
    )

    # What to emphasize
    emphasis: list[str] = Field(
        default_factory=lambda: ["facts", "decisions", "constraints", "tasks"],
        description="Elements to preserve with higher priority",
    )
