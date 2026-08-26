"""CLI entry point for agent-handoff."""

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from agent_handoff import __version__
from agent_handoff.compressor import compress_content, count_tokens_approx
from agent_handoff.config import TARGET_NAMES, get_profile
from agent_handoff.evaluator import evaluate, generate_report
from agent_handoff.benchmark.runner import BenchmarkRunner
from agent_handoff.provider.openai import OpenAIProvider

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
    input_file: Optional[Path] = typer.Argument(None, help="Markdown file to compress (omit for stdin)"),
    target: str = typer.Option(
        "generic",
        "--target",
        "-t",
        help=f"Target AI agent: {', '.join(TARGET_NAMES)}",
    ),
    output: bool = typer.Option(
        False,
        "--output",
        "-o",
        help="Also write to <input>.handoff.md (stdin mode: write to output.handoff.md)",
    ),
    stdout: bool = typer.Option(
        False,
        "--stdout",
        help="Print compressed output to stdout (default for stdin mode)",
    ),
    compact: bool = typer.Option(
        False,
        "--compact",
        help="Dense output: minimize whitespace, reduce tokens",
    ),
) -> None:
    """Compress markdown input into compact context for an AI agent.

    Examples:

        # Compress file, write to <file>.handoff.md

        handoff compress input.md -t claude

        # Pipe from clipboard (macOS), print to stdout

        pbpaste | handoff compress -t chatgpt

        # Dense output for token savings

        pbpaste | handoff compress -t chatgpt --compact --stdout | pbcopy
    """
    if target not in TARGET_NAMES:
        console.print(f"[red]Error:[/red] Unknown target: {target}")
        console.print(f"Available targets: {', '.join(TARGET_NAMES)}")
        raise typer.Exit(1)

    profile = get_profile(target)

    # Read input: file or stdin
    if input_file is not None:
        if not input_file.exists():
            console.print(f"[red]Error:[/red] File not found: {input_file}")
            raise typer.Exit(1)
        content = input_file.read_text()
        default_output_path = input_file.with_suffix(".handoff.md")
    else:
        # Read from stdin
        if sys.stdin.isatty():
            console.print("[yellow]Paste content, then press Ctrl+D (Unix) or Ctrl+Z (Windows):[/yellow]")
        content = sys.stdin.read()
        if not content.strip():
            console.print("[red]Error:[/red] No input provided")
            raise typer.Exit(1)
        default_output_path = Path("output.handoff.md")

    # Compress
    before_tokens = count_tokens_approx(content)
    compressed = compress_content(content, profile, compact=compact)
    after_tokens = count_tokens_approx(compressed)
    reduction = ((before_tokens - after_tokens) / before_tokens * 100) if before_tokens > 0 else 0

    # Output
    if stdout or input_file is None:
        # Print to stdout (no extra newline in compact mode)
        end = "" if compact else "\n"
        console.print(compressed, end=end)
    elif output:
        # Write to file
        out_path = default_output_path
        out_path.write_text(compressed)
        console.print(f"\nOutput written to: [bold]{out_path}[/bold]")
    else:
        # Default: write to file for file mode
        out_path = default_output_path
        out_path.write_text(compressed)
        console.print(f"\nOutput written to: [bold]{out_path}[/bold]")

    # Stats (always show)
    table = Table(title="Token Statistics", show_header=False)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Before", f"{before_tokens:,}")
    table.add_row("After", f"{after_tokens:,}")
    table.add_row("Reduction", f"{reduction:.1f}%")
    console.print(table)


@app.command("evaluate")
def evaluate_cmd(
    raw: Path = typer.Option(..., "--raw", "-r", help="Raw input file"),
    handoff: Path = typer.Option(..., "--handoff", "-h", help="Handoff output file"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output report file"),
    case_name: str = typer.Option("unnamed", "--case", "-c", help="Case name for report"),
) -> None:
    """Evaluate handoff compression quality.

    Compares raw input with handoff output to measure information preservation.

    Examples:

        # Evaluate compression
        handoff evaluate --raw input.md --handoff input.handoff.md

        # With case name and output
        handoff evaluate --raw raw.md --handoff compressed.md --case "auth-module" --output report.md
    """
    if not raw.exists():
        console.print(f"[red]Error:[/red] Raw file not found: {raw}")
        raise typer.Exit(1)

    if not handoff.exists():
        console.print(f"[red]Error:[/red] Handoff file not found: {handoff}")
        raise typer.Exit(1)

    raw_content = raw.read_text()
    handoff_content = handoff.read_text()

    # Run evaluation
    result = evaluate(
        raw=raw_content,
        handoff=handoff_content,
        case_name=case_name,
    )

    # Generate report
    report = generate_report(result)

    # Output
    if output:
        output.write_text(report)
        console.print(f"\nReport written to: [bold]{output}[/bold]")
    else:
        console.print(report)

    # Show summary
    table = Table(title="Evaluation Summary", show_header=False)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Preservation", f"{result.preservation_score:.1%}")
    table.add_row("Compression", f"{result.compression_ratio:.1%}")
    table.add_row("Verdict", result.verdict)
    console.print(table)


@app.command("benchmark")
def benchmark_cmd(
    case: Path = typer.Option(
        ..., "--case", "-c",
        help="Case directory (containing raw_input.md and task.md)"),
    target_model: str = typer.Option(
        ..., "--model", "-m", help="Target LLM model (required)"),
    judge_model: str = typer.Option(
        ..., "--judge", "-j", help="Judge LLM model (required)"),
    output: Optional[Path] = typer.Option(
        None, "--output", "-o", help="Output directory"),
    temperature: float = typer.Option(
        0.0, "--temperature", help="Temperature for target model"),
    judge_temperature: float = typer.Option(
        0.0, "--judge-temperature", help="Temperature for judge model"),
    seed: int | None = typer.Option(
        None, "--seed",
        help="Explicit seed (default: unique random per run; recorded in metadata)"),
    profile: str = typer.Option(
        "generic", "--profile",
        help=f"Compression profile: {', '.join(TARGET_NAMES)}"),
    compact: bool = typer.Option(
        False, "--compact", help="Use compressor compact mode"),
    pair_id: str | None = typer.Option(
        None, "--pair-id", help="Counterbalanced pair identifier"),
    pair_index: int = typer.Option(
        0, "--pair-index", min=0,
        help="Position within pair (assignment flips per index)"),
) -> None:
    """Run A/B benchmark experiment.

    Compares raw context vs handoff context on the same task using LLM judges.
    Each run gets a unique random seed by default; runs sharing --pair-id with
    different --pair-index values are counterbalanced (A/B flipped).

    Requires environment variables:
    - OPENAI_API_KEY: API key for LLM calls
    - OPENAI_API_BASE: API endpoint (optional, defaults to api.openai.com)

    Examples:

        # Counterbalanced pair of runs on case 06 (Experiment A shape)
        handoff benchmark --case dogfood/benchmark/06-claude-cli-real \
            --model deepseek-chat --judge deepseek-chat \
            --pair-id expA-case06 --pair-index 0
        handoff benchmark --case dogfood/benchmark/06-claude-cli-real \
            --model deepseek-chat --judge deepseek-chat \
            --pair-id expA-case06 --pair-index 1
    """
    # Validate case directory
    if not case.exists():
        console.print(f"[red]Error:[/red] Case directory not found: {case}")
        raise typer.Exit(1)

    if not (case / "raw_input.md").exists():
        console.print(f"[red]Error:[/red] raw_input.md not found in {case}")
        raise typer.Exit(1)

    if not (case / "task.md").exists():
        console.print(f"[red]Error:[/red] task.md not found in {case}")
        raise typer.Exit(1)

    if profile not in TARGET_NAMES:
        console.print(f"[red]Error:[/red] Unknown profile: {profile}")
        console.print(f"Available profiles: {', '.join(TARGET_NAMES)}")
        raise typer.Exit(1)

    # Initialize provider
    provider = OpenAIProvider()
    if not provider.validate():
        console.print("[red]Error:[/red] OPENAI_API_KEY not set")
        console.print("Set it with: export OPENAI_API_KEY=your-key")
        raise typer.Exit(1)

    # Determine output directory
    if output is None:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        output = Path(f"dogfood/runs/{timestamp}-{case.name}")

    # Run benchmark
    console.print(f"[bold]Running benchmark:[/bold] {case.name}")
    console.print(f"Target: {target_model} | Judge: {judge_model}")
    console.print()

    runner = BenchmarkRunner(
        provider=provider,
        target_model=target_model,
        judge_model=judge_model,
        temperature=temperature,
        judge_temperature=judge_temperature,
        random_seed=seed,
        pair_id=pair_id,
        pair_index=pair_index,
        compression_profile=profile,
        compact=compact,
    )

    try:
        result = runner.run(case, output)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)

    # Show summary
    v = result.verdict
    m = result.metadata

    table = Table(title="Benchmark Result", show_header=False)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Case", m.case)
    table.add_row(f"Raw Tokens ({m.tokenizer})", f"{m.raw_tokens:,}")
    table.add_row("Handoff Tokens", f"{m.handoff_tokens:,}")
    table.add_row("Delta", f"{m.handoff_tokens - m.raw_tokens:+,}")
    table.add_row("Preferred", v.preferred)
    table.add_row("Overall", v.overall)
    console.print(table)

    console.print(f"\nResults saved to: [bold]{output}[/bold]")


if __name__ == "__main__":
    app()
