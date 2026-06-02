#!/usr/bin/env python3
"""
Research Paper Agent — CLI entry point.

Commands:
  process [pdf]   Extract + analyze a paper (pick from input/ if no path given)
  list            List all processed papers
  show <slug>     Print the study notes for a paper
"""

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

# Allow running as `python main.py` from the project root
sys.path.insert(0, str(Path(__file__).parent))

from research_agent.config import OUTPUT_DIR
INPUT_DIR = Path(__file__).parent / "input"
INPUT_DIR.mkdir(exist_ok=True)

from research_agent.extractor.pdf_extractor import estimate_tokens, extract_markdown, infer_title, slugify
from research_agent.extractor.section_parser import detect_sections, get_section_names
from research_agent.extractor.image_extractor import (
    extract_images,
    detect_vector_only_figures,
    group_by_output_section,
)
from research_agent.notes.writer import (
    get_paper_dir,
    write_paper_markdown,
    write_project_guide,
    write_study_notes,
    write_summary,
)

console = Console()


# ──────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────

def _pick_from_input() -> Path:
    """Interactively pick a PDF from the input/ folder."""
    pdfs = sorted(INPUT_DIR.glob("*.pdf"))
    if not pdfs:
        console.print(
            f"[yellow]No PDFs found in [bold]input/[/bold] folder.[/yellow]\n"
            f"Drop a PDF into [cyan]{INPUT_DIR}[/cyan] and run again."
        )
        raise SystemExit(0)

    console.print(f"\n[bold]Papers in input/[/bold]\n")
    for i, pdf in enumerate(pdfs, 1):
        size_kb = pdf.stat().st_size // 1024
        console.print(f"  [cyan]{i}[/cyan]  {pdf.name}  [dim]({size_kb} KB)[/dim]")

    console.print()
    choice = click.prompt("Select a paper", type=click.IntRange(1, len(pdfs)))
    return pdfs[choice - 1]



def _run_analysis(paper_markdown: str, field: str, deep: bool) -> dict[str, str]:
    """Run all six analysis passes and return results keyed by name."""
    from research_agent.agents.assumptions import find_assumptions
    from research_agent.agents.deep_dive import find_deep_dive_topics
    from research_agent.agents.equations import explain_equations
    from research_agent.agents.methodology import explain_methodology
    from research_agent.agents.project_guide import generate_project_guide
    from research_agent.agents.summarizer import summarize

    results: dict[str, str] = {}

    steps = [
        ("Summary",        lambda: summarize(paper_markdown, field=field, deep=deep)),
        ("Methodology",    lambda: explain_methodology(paper_markdown, deep=deep)),
        ("Equations",      lambda: explain_equations(paper_markdown, deep=deep)),
        ("Assumptions",    lambda: find_assumptions(paper_markdown, deep=deep)),
        ("Project guide",  lambda: generate_project_guide(paper_markdown, deep=deep)),
        ("Deep-dive topics", lambda: find_deep_dive_topics(paper_markdown, deep=deep)),
    ]

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
        for name, fn in steps:
            task = progress.add_task(f"[cyan]{name}...[/cyan]", total=None)
            results[name] = fn()
            progress.update(task, description=f"[green]✓ {name}[/green]", completed=True)

    return results


# ──────────────────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────────────────

@click.group()
def cli():
    """Research Paper Agent — understand papers faster."""


@cli.command()
@click.argument("pdf_path", type=click.Path(path_type=Path), required=False, default=None)
@click.option("--field", default="machine learning", show_default=True,
              help="Research field (e.g. 'optimization', 'finance') for field-aware prompting.")
@click.option("--deep", is_flag=True, default=False,
              help="Use claude-opus-4-8 (slower, better for dense math).")
@click.option("--vision", is_flag=True, default=False,
              help="Send extracted figures to Claude Vision for descriptions (small extra cost).")
def process(pdf_path: Path, field: str, deep: bool, vision: bool):
    """Extract and fully analyze a paper. Omit path to pick from input/ folder."""

    if pdf_path is None:
        pdf_path = _pick_from_input()
    elif not pdf_path.exists():
        console.print(f"[red]File not found:[/red] {pdf_path}")
        raise SystemExit(1)

    console.print(Panel(f"[bold]Processing:[/bold] {pdf_path.name}", style="blue"))

    # ── Step 1: Extract markdown ─────────────────────────
    with console.status("[cyan]Extracting text from PDF...[/cyan]"):
        try:
            paper_markdown = extract_markdown(pdf_path)
        except ValueError as e:
            console.print(f"[red]Extraction error:[/red] {e}")
            raise SystemExit(1)

    title = infer_title(paper_markdown, pdf_path)
    slug = slugify(title)
    token_estimate = estimate_tokens(paper_markdown)
    sections = detect_sections(paper_markdown)
    section_names = get_section_names(sections)

    console.print(f"[green]✓ Extracted[/green] {len(paper_markdown):,} chars (~{token_estimate:,} tokens)")
    console.print(f"  Title: [bold]{title}[/bold]")
    console.print(f"  Slug:  [dim]{slug}[/dim]")
    console.print(f"  Sections: {', '.join(section_names[:8])}")

    if token_estimate > 180_000:
        console.print(f"[yellow]Warning:[/yellow] Paper is very long (~{token_estimate:,} tokens). Analysis may be slower.")

    paper_dir = get_paper_dir(slug, OUTPUT_DIR)

    # ── Step 2: Extract images ────────────────────────────
    images_dir = paper_dir / "images"
    figures = []
    vector_figures = []

    with console.status("[cyan]Extracting figures from PDF...[/cyan]"):
        try:
            figures = extract_images(Path(pdf_path), images_dir, section_names)
            vector_figures = detect_vector_only_figures(Path(pdf_path), figures)
        except Exception as e:
            console.print(f"[yellow]Figure extraction skipped:[/yellow] {e}")

    if figures:
        console.print(f"[green]✓ Extracted[/green] {len(figures)} figure(s)")
    if vector_figures:
        console.print(f"[yellow]  ⚠ {len(vector_figures)} vector-only figure(s) flagged (not extractable)[/yellow]")

    section_figures = group_by_output_section(figures)

    # ── Step 3: Save paper.md ────────────────────────────
    write_paper_markdown(paper_dir, title, paper_markdown)
    console.print(f"[green]✓ Saved[/green] paper.md")

    # ── Step 4: Optional Vision descriptions ─────────────
    if vision and figures:
        from research_agent.agents.figure_describer import describe_figures, inject_descriptions_into_markdown
        console.print()
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
            task = progress.add_task(f"[cyan]Describing {len(figures)} figure(s) via Vision...[/cyan]", total=None)
            descriptions = describe_figures(figures, deep=deep)
            progress.update(task, description=f"[green]✓ Vision descriptions done[/green]", completed=True)

        enriched = inject_descriptions_into_markdown(paper_markdown, figures, descriptions)
        paper_markdown = enriched
        # Overwrite paper.md with enriched version
        write_paper_markdown(paper_dir, title, paper_markdown)

    # ── Step 5: Run analysis ──────────────────────────────
    console.print()
    console.print("[bold]Running analysis...[/bold]")
    results = _run_analysis(paper_markdown, field=field, deep=deep)

    # ── Step 6: Write output files ────────────────────────
    write_summary(paper_dir, title, results["Summary"],
                  figures=section_figures, vector_figures=vector_figures)
    write_study_notes(
        paper_dir, title,
        summary=results["Summary"],
        equations=results["Equations"],
        assumptions=results["Assumptions"],
        methodology=results["Methodology"],
        deep_dive=results["Deep-dive topics"],
        figures=section_figures,
        vector_figures=vector_figures,
    )
    write_project_guide(paper_dir, title, results["Project guide"],
                        figures=section_figures, vector_figures=vector_figures)

    console.print()
    console.print(Panel(
        f"[bold green]Done![/bold green]\n\n"
        f"Output folder: [cyan]{paper_dir}[/cyan]\n\n"
        f"  [dim]paper.md[/dim]         — full paper as markdown\n"
        f"  [dim]summary.md[/dim]       — plain language + technical summary\n"
        f"  [dim]study_notes.md[/dim]   — methodology, equations, assumptions, go-deeper\n"
        f"  [dim]project_guide.md[/dim] — project formation steps\n"
        + (f"  [dim]images/[/dim]          — {len(figures)} extracted figure(s)\n" if figures else ""),
        style="green",
    ))



@cli.command(name="list")
def list_papers():
    """List all processed papers."""
    if not OUTPUT_DIR.exists() or not any(OUTPUT_DIR.iterdir()):
        console.print("[dim]No papers processed yet. Run 'process' to get started.[/dim]")
        return

    table = Table(title="Processed Papers", show_header=True, header_style="bold cyan")
    table.add_column("Slug", style="cyan", no_wrap=True)
    table.add_column("Title")
    table.add_column("Figures", justify="right")

    for paper_dir in sorted(OUTPUT_DIR.iterdir()):
        if not paper_dir.is_dir():
            continue
        paper_md = paper_dir / "paper.md"
        if not paper_md.exists():
            continue
        first_line = paper_md.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        images_dir = paper_dir / "images"
        fig_count = len(list(images_dir.glob("*.png")) + list(images_dir.glob("*.jpg"))) if images_dir.exists() else 0
        table.add_row(paper_dir.name, first_line, str(fig_count) if fig_count else "—")

    console.print(table)


@cli.command()
@click.argument("slug")
@click.option("--file", "filename", default="study_notes.md", show_default=True,
              help="Which file to show (summary.md, project_guide.md, paper.md).")
def show(slug: str, filename: str):
    """Print a paper's notes to the terminal."""
    paper_dir = OUTPUT_DIR / slug
    target = paper_dir / filename
    if not target.exists():
        console.print(f"[red]File not found:[/red] {target}")
        raise SystemExit(1)
    console.print(Markdown(target.read_text(encoding="utf-8")))


if __name__ == "__main__":
    cli()
