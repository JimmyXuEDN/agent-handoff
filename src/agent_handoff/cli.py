"""CLI entry point for agent-handoff."""

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from agent_handoff import __version__
from agent_handoff.compressor import compress_content, count_tokens_approx
from agent_handoff.config import TARGET_NAMES, get_profile

app = typer.Typer(
    name="handoff",
    help="Transform verbose LLM output into compact context for AI agent collaboration.",
    no_args_is_help=True,
)
console = Console()


def version_callback(value: bool) -> None:
    if value:
        console.print(f"handoff v{__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        "-v",
        help="Show version and exit.",
        callback=version_callback,
        is_eager=True,
    ),
) -> None:
    """agent-handoff — Context transformation for AI agent collaboration."""


@app.command()
def compress(
    input_file: Path = typer.Argument(..., help="Markdown file to compress"),
    target: str = typer.Option(
        "generic",
        "--target",
        "-t",
        help=f"Target AI agent: {', '.join(TARGET_NAMES)}",
    ),
) -> None:
    """Compress markdown input into compact context for an AI agent."""

    if not input_file.exists():
        console.print(f"[red]Error:[/red] File not found: {input_file}")
        raise typer.Exit(1)

    if target not in TARGET_NAMES:
        console.print(f"[red]Error:[/red] Unknown target: {target}")
        console.print(f"Available targets: {', '.join(TARGET_NAMES)}")
        raise typer.Exit(1)

    profile = get_profile(target)
    content = input_file.read_text()

    before_tokens = count_tokens_approx(content)
    compressed = compress_content(content, profile)
    after_tokens = count_tokens_approx(compressed)
    reduction = ((before_tokens - after_tokens) / before_tokens * 100) if before_tokens > 0 else 0

    output_path = input_file.with_suffix(".handoff.md")
    output_path.write_text(compressed)

    table = Table(title="Token Statistics", show_header=False)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Before", f"{before_tokens:,}")
    table.add_row("After", f"{after_tokens:,}")
    table.add_row("Reduction", f"{reduction:.1f}%")
    console.print(table)
    console.print(f"\nOutput written to: [bold]{output_path}[/bold]")


if __name__ == "__main__":
    app()
