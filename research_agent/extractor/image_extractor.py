"""
Extract raster images from a PDF using PyMuPDF, map them to paper sections
by page number, and detect pages with figure captions but no extractable images
(vector-only figures like TikZ diagrams).
"""

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import fitz  # PyMuPDF


# Minimum pixel dimensions to keep — filters logos, bullets, decorative elements
MIN_WIDTH = 100
MIN_HEIGHT = 100

# Cap longest side before saving (keeps file sizes reasonable)
MAX_DIMENSION = 1200

# Regex to find figure captions like "Figure 1:", "Fig. 2:", "FIGURE 3:"
_CAPTION_RE = re.compile(r"\b(?:Figure|Fig\.?)\s+(\d+)", re.IGNORECASE)

# Heuristic: map a paper section name to one of our output section keys
_OUTPUT_SECTION_MAP = {
    "methodology": ["method", "architecture", "model", "pipeline", "algorithm",
                    "approach", "framework", "design", "proposed", "system"],
    "results":     ["result", "experiment", "evaluation", "benchmark",
                    "performance", "ablation", "comparison"],
    "project":     ["implement", "training", "setup", "dataset", "reproducib"],
    "summary":     ["abstract", "introduction", "conclusion", "overview",
                    "related", "background"],
}


@dataclass
class Figure:
    index: int          # 1-based counter across the whole PDF
    page_num: int       # 0-based page index
    ext: str            # "png" or "jpeg"
    width: int
    height: int
    path: Optional[Path] = None          # set after saving to disk
    paper_section: str = ""              # nearest section header name
    output_section: str = "methodology" # which output file section it maps to


def _map_to_output_section(section_name: str) -> str:
    name = section_name.lower()
    for output_key, keywords in _OUTPUT_SECTION_MAP.items():
        if any(kw in name for kw in keywords):
            return output_key
    return "methodology"


def _build_page_section_map(pdf_path: Path, section_names: List[str]) -> Dict[int, str]:
    """
    Search each page's text for section header strings.
    Returns {page_index: section_name} for the first page each section appears on.
    Uses normalised whitespace comparison so '1  Introduction' matches '1 Introduction'.
    """
    import unicodedata

    def _norm(s: str) -> str:
        s = unicodedata.normalize("NFKC", s)
        return re.sub(r"\s+", " ", s).strip()

    doc = fitz.open(str(pdf_path))
    page_to_section: Dict[int, str] = {}
    found: set = set()

    # Skip internal labels that aren't real section text
    skip = {"header", "body", ""}

    for page_idx in range(len(doc)):
        raw = doc[page_idx].get_text()
        page_norm = _norm(raw)
        for sec_name in section_names:
            if sec_name in found or sec_name in skip:
                continue
            if _norm(sec_name) in page_norm:
                found.add(sec_name)
                # Only update if this page doesn't already have a section assigned
                if page_idx not in page_to_section:
                    page_to_section[page_idx] = sec_name

    doc.close()
    return page_to_section


def _assign_section(page_num: int, page_section_map: Dict[int, str]) -> str:
    """Return the section name in effect on a given page (nearest earlier entry)."""
    current = "header"
    for pg, sec in sorted(page_section_map.items()):
        if pg <= page_num:
            current = sec
        else:
            break
    return current


def extract_images(pdf_path: Path, images_dir: Path, section_names: List[str]) -> List[Figure]:
    """
    Extract all raster XObject images from the PDF, save them to images_dir,
    and assign each to its paper section and output section.
    Returns the list of Figure objects (already saved to disk).
    """
    images_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(str(pdf_path))
    page_section_map = _build_page_section_map(pdf_path, section_names)

    figures: List[Figure] = []
    index = 1

    for page_idx in range(len(doc)):
        page = doc[page_idx]
        image_list = page.get_images(full=True)

        for img_ref in image_list:
            xref = img_ref[0]
            try:
                base_image = doc.extract_image(xref)
            except Exception:
                continue

            w, h = base_image["width"], base_image["height"]
            if w < MIN_WIDTH or h < MIN_HEIGHT:
                continue

            ext = base_image["ext"]
            if ext not in ("png", "jpeg", "jpg"):
                ext = "png"
            ext = ext.replace("jpg", "jpeg")

            image_bytes = base_image["image"]

            # Resize if needed using fitz pixmap
            if max(w, h) > MAX_DIMENSION:
                scale = MAX_DIMENSION / max(w, h)
                pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, int(w * scale), int(h * scale)))
                pix = fitz.Pixmap(doc, xref)
                pix = pix.tobytes("png")
                image_bytes = pix
                ext = "png"

            save_ext = "jpg" if ext == "jpeg" else ext
            filename = f"figure_{index}.{save_ext}"
            save_path = images_dir / filename
            save_path.write_bytes(image_bytes)

            paper_section = _assign_section(page_idx, page_section_map)
            output_section = _map_to_output_section(paper_section)

            figures.append(Figure(
                index=index,
                page_num=page_idx,
                ext=ext,
                width=w,
                height=h,
                path=save_path,
                paper_section=paper_section,
                output_section=output_section,
            ))
            index += 1

    doc.close()
    return figures


def detect_vector_only_figures(pdf_path: Path, figures: List[Figure]) -> List[Tuple[int, int, str]]:
    """
    Find pages that have a figure caption ("Figure N:") in their text but no
    raster image was extracted from that page. These are vector-only figures.

    Returns list of (figure_number, page_num_1based, caption_text) tuples.
    """
    extracted_pages = {f.page_num for f in figures}
    doc = fitz.open(str(pdf_path))
    vector_figures: List[Tuple[int, int, str]] = []

    for page_idx in range(len(doc)):
        page_text = doc[page_idx].get_text()
        captions = _CAPTION_RE.findall(page_text)
        if captions and page_idx not in extracted_pages:
            for fig_num in captions:
                # Find the caption line for context
                for line in page_text.splitlines():
                    if re.search(rf"\b(?:Figure|Fig\.?)\s+{fig_num}\b", line, re.IGNORECASE):
                        vector_figures.append((int(fig_num), page_idx + 1, line.strip()))
                        break

    doc.close()
    return vector_figures


def group_by_output_section(figures: List[Figure]) -> Dict[str, List[Figure]]:
    """Group figures by their output_section key for use in writer.py."""
    groups: Dict[str, List[Figure]] = {}
    for fig in figures:
        groups.setdefault(fig.output_section, []).append(fig)
    return groups
