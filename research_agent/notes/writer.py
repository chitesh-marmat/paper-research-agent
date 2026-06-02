"""Write all analysis outputs to the paper's output directory."""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from research_agent.extractor.image_extractor import Figure


def get_paper_dir(slug: str, output_root: Path) -> Path:
    paper_dir = output_root / slug
    paper_dir.mkdir(parents=True, exist_ok=True)
    return paper_dir


def _figures_block(figures: List["Figure"], paper_dir: Path) -> str:
    """
    Render a markdown block of embedded figure images.
    Paths are relative from the paper_dir so they work in VS Code preview.
    """
    if not figures:
        return ""
    lines = ["\n---\n**Figures:**\n"]
    for fig in figures:
        if fig.path and fig.path.exists():
            rel = fig.path.relative_to(paper_dir)
            lines.append(f"![Figure {fig.index}]({rel})\n")
    return "\n".join(lines)


def _vector_flags_block(vector_figures: List, section_key: str) -> str:
    """
    Render warning placeholders for vector-only figures that belong to this
    output section. vector_figures is a list of (fig_num, page_1based, caption).
    """
    if not vector_figures:
        return ""
    lines = []
    for fig_num, page, caption in vector_figures:
        lines.append(
            f"\n> ⚠️ **Figure {fig_num}** — Vector graphic (e.g. TikZ), "
            f"could not be extracted automatically. "
            f"Refer to the original paper, page {page}.\n"
            f"> *Caption:* {caption}\n"
        )
    return "\n".join(lines)


def write_paper_markdown(paper_dir: Path, title: str, markdown_text: str) -> Path:
    path = paper_dir / "paper.md"
    content = f"# {title}\n\n*Extracted: {datetime.now().strftime('%Y-%m-%d')}*\n\n---\n\n{markdown_text}"
    path.write_text(content, encoding="utf-8")
    return path


def write_summary(
    paper_dir: Path,
    title: str,
    summary: str,
    figures: Optional[Dict[str, List["Figure"]]] = None,
    vector_figures: Optional[List] = None,
) -> Path:
    path = paper_dir / "summary.md"
    fig_block = _figures_block((figures or {}).get("summary", []), paper_dir)
    vec_block = _vector_flags_block(
        [v for v in (vector_figures or []) if True],  # summary gets all unassigned vector figs
        "summary"
    )
    content = (
        f"# Summary — {title}\n\n"
        f"*Generated: {datetime.now().strftime('%Y-%m-%d')}*\n\n"
        f"---\n\n"
        f"{summary}"
        f"{fig_block}"
        f"{vec_block}"
    )
    path.write_text(content, encoding="utf-8")
    return path


def write_study_notes(
    paper_dir: Path,
    title: str,
    summary: str,
    equations: str,
    assumptions: str,
    methodology: str,
    deep_dive: str,
    figures: Optional[Dict[str, List["Figure"]]] = None,
    vector_figures: Optional[List] = None,
) -> Path:
    path = paper_dir / "study_notes.md"
    figs = figures or {}
    vecs = vector_figures or []

    methodology_figs = _figures_block(figs.get("methodology", []), paper_dir)
    results_figs = _figures_block(figs.get("results", []), paper_dir)
    methodology_vecs = _vector_flags_block([v for v in vecs], "methodology")

    content = f"""# Study Notes — {title}

*Generated: {datetime.now().strftime('%Y-%m-%d')}*

---

## Summary

{summary}

{results_figs}

---

## Methodology

{methodology}

{methodology_figs}{methodology_vecs}

---

## Equations

{equations}

---

## Key Assumptions

{assumptions}

---

## Go Deeper

{deep_dive}
"""
    path.write_text(content, encoding="utf-8")
    return path


def write_project_guide(
    paper_dir: Path,
    title: str,
    guide: str,
    figures: Optional[Dict[str, List["Figure"]]] = None,
    vector_figures: Optional[List] = None,
) -> Path:
    path = paper_dir / "project_guide.md"
    fig_block = _figures_block((figures or {}).get("project", []), paper_dir)
    content = (
        f"# Project Guide — {title}\n\n"
        f"*Generated: {datetime.now().strftime('%Y-%m-%d')}*\n\n"
        f"---\n\n"
        f"{guide}"
        f"{fig_block}"
    )
    path.write_text(content, encoding="utf-8")
    return path
