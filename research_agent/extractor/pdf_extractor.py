import re
from pathlib import Path
from typing import Union

from markitdown import MarkItDown


def extract_markdown(pdf_path: Union[str, Path]) -> str:
    """Convert a PDF to clean markdown using Microsoft markitdown."""
    md = MarkItDown()
    result = md.convert(str(pdf_path))
    text = result.text_content

    if not text or len(text.strip()) < 200:
        raise ValueError(
            "Extraction produced almost no text. The PDF may be a scanned image. "
            "Pre-process it with OCR (e.g. Adobe Acrobat, Tesseract) and retry."
        )

    return text.strip()


def estimate_tokens(text: str) -> int:
    """Rough token estimate: 1 token ≈ 4 characters."""
    return len(text) // 4


def slugify(title: str) -> str:
    """Turn a paper title into a filesystem-safe slug."""
    slug = title.lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    slug = slug[:80].strip("-")
    return slug or "paper"


def infer_title(markdown_text: str, pdf_path: Union[str, Path]) -> str:
    """
    Heuristically pull the paper title from the first non-empty lines.
    Falls back to the PDF filename if nothing usable is found.
    """
    lines = [l.strip() for l in markdown_text.splitlines() if l.strip()]
    for line in lines[:10]:
        cleaned = re.sub(r"^#+\s*", "", line)
        if 10 < len(cleaned) < 200 and not cleaned.lower().startswith(("abstract", "introduction", "arxiv")):
            return cleaned
    return pdf_path.stem
