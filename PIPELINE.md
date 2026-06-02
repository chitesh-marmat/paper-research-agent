# Extraction Pipeline

This document describes how the tool processes a PDF from start to finish.

## Overview

```
PDF
 │
 ▼
markitdown ──────────────────────► Full paper markdown
 │
 ├─► section_parser ──────────────► Section names (Abstract, Methods, Results…)
 │
 ├─► image_extractor (PyMuPDF) ───► Raster figures → images/ + vector-only warnings
 │
 └─► 6 LLM passes (sequential)
      │
      ├─ Summarizer        ──► Plain-language + technical summary + key contributions
      ├─ Methodology       ──► Step-by-step breakdown, design choices, results
      ├─ Equations         ──► Every equation: symbols, role, intuition
      ├─ Assumptions       ──► Explicit + implicit, impact if violated
      ├─ Project Guide     ──► Dataset, setup, implementation steps, pitfalls
      └─ Deep Dive         ──► 6–8 load-bearing concepts to study further
           │
           ▼
      writer.py
           │
           ├─► paper.md
           ├─► summary.md
           ├─► study_notes.md
           └─► project_guide.md
```

---

## Step 1 — Text Extraction (`markitdown`)

**File:** `research_agent/extractor/pdf_extractor.py`

Microsoft's [`markitdown`](https://github.com/microsoft/markitdown) library converts the PDF into clean markdown. It preserves headings, tables, and inline math better than raw PDF text dumps.

- The extracted text is validated — if it comes back nearly empty (under 200 characters), the PDF is likely a scanned image with no embedded text. The tool raises a clear error and asks you to pre-process with OCR (Tesseract, Adobe Acrobat) before retrying.
- The title is inferred heuristically from the first non-empty lines of the extracted text, with a fallback to the PDF filename.
- A token estimate is computed (1 token ≈ 4 characters) and a warning is shown if the paper exceeds 180,000 tokens.

---

## Step 2 — Section Detection (regex parser)

**File:** `research_agent/extractor/section_parser.py`

The markdown text is split into named sections by detecting three header patterns:

- **Markdown headers** — `## Introduction`, `### Background`
- **Numbered academic headers** — `2.1 Related Work`, `3.1.2 Architecture Overview` (short lines starting with a number, with a capital-letter title)
- **Standalone keyword headers** — `Abstract`, `Conclusion`, `References`, `Methodology`, etc.

Section names are passed to the image extractor so figures can be mapped to the right part of the paper, and they are shown in the CLI output as a quick sanity check that the paper was parsed correctly. If no sections are detected, the whole document is treated as a single `body` section.

---

## Step 3 — Figure Extraction (PyMuPDF)

**File:** `research_agent/extractor/image_extractor.py`

[PyMuPDF](https://pymupdf.readthedocs.io/) (`fitz`) extracts raster images directly from the PDF's internal XObject stream — the same images embedded in the file, not screenshots of pages.

Each extracted image is:
- **Filtered** by minimum dimensions (100×100 px) to drop logos, bullets, and decorative elements
- **Resized** if the longest side exceeds 1200px, to keep file sizes reasonable
- **Assigned** to its nearest paper section by page number
- **Bucketed** into one of four output sections based on the section name: `summary`, `methodology`, `results`, or `project`

**Vector-only figures:** Pages that have a figure caption (`Figure N:`) but no extractable raster image — typically TikZ diagrams or other vector graphics rendered at display time — are flagged separately. These appear as warning blocks in the output notes, pointing back to the original PDF page number.

---

## Step 4 — LLM Analysis (six sequential passes)

**Files:** `research_agent/agents/`, `research_agent/prompts/templates.py`

All six agents call the same router (`research_agent/agents/_client.py`) which dispatches to the active provider. The full paper markdown is sent as context on every pass.

| Pass | Agent file | What it produces |
|------|-----------|-----------------|
| Summary | `summarizer.py` | Plain-language paragraph, technical paragraph, 4–7 key contributions |
| Methodology | `methodology.py` | Problem formulation, algorithm steps, design choices, experimental setup, results |
| Equations | `equations.py` | Every significant equation with symbol definitions, paper role, and intuition |
| Assumptions | `assumptions.py` | Explicit + implicit assumptions grouped as mathematical vs practical, with impact analysis |
| Project Guide | `project_guide.py` | Dataset, environment, numbered implementation steps, hyperparameter table, training procedure, pitfalls |
| Deep Dive | `deep_dive.py` | 6–8 under-explained concepts with pointers to where they appear and why they matter |

All prompts are defined in `research_agent/prompts/templates.py`. System prompts are defined inline in each agent file. The user profile from `research_agent/user_profile.py` is prepended to every system prompt.

The Claude provider uses **prompt caching** — the paper text is sent as a cached `ephemeral` block, so it is only billed once across all six calls on the same run.

---

## Step 5 — Output Writing

**File:** `research_agent/notes/writer.py`

Results are assembled into four markdown files inside `output/<paper-slug>/`:

| File | Contents |
|------|----------|
| `paper.md` | Full extracted paper markdown |
| `summary.md` | Summary pass output + figures from the summary/results sections |
| `study_notes.md` | All six passes combined into one study reference, with figures inline |
| `project_guide.md` | Project guide pass output + implementation-relevant figures |

Figures are embedded as relative image links (`images/figure_N.png`), so they render correctly in VS Code's markdown preview without any path adjustments.
