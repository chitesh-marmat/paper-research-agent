"""
Figure description via the active provider's vision API.
Falls back gracefully if the provider does not support vision.
"""

import re
from typing import Dict, List, TYPE_CHECKING

from research_agent.agents._client import vision_call
from research_agent.config import PROVIDER, PROVIDER_HAS_VISION

if TYPE_CHECKING:
    from research_agent.extractor.image_extractor import Figure


def describe_figures(figures: List["Figure"], deep: bool = False) -> Dict[int, str]:
    """
    Send each figure to the active provider's vision API.
    Returns {figure_index: description}. Skips providers without vision support.
    """
    if not figures:
        return {}

    if not PROVIDER_HAS_VISION.get(PROVIDER, False):
        return {}

    descriptions: Dict[int, str] = {}
    for fig in figures:
        if not fig.path or not fig.path.exists():
            continue
        image_bytes = fig.path.read_bytes()
        desc = vision_call(image_bytes, fig.ext)
        if desc:
            descriptions[fig.index] = desc

    return descriptions


def inject_descriptions_into_markdown(
    markdown_text: str,
    figures: List["Figure"],
    descriptions: Dict[int, str],
) -> str:
    """
    Insert Vision descriptions into paper.md below each 'Figure N' caption line.
    """
    _cap_re = re.compile(r"\b(?:Figure|Fig\.?)\s+(\d+)\b", re.IGNORECASE)
    lines = markdown_text.splitlines()
    result = []

    for line in lines:
        result.append(line)
        m = _cap_re.search(line)
        if m:
            fig_num = int(m.group(1))
            matched = next((f for f in figures if f.index == fig_num), None)
            if matched and fig_num in descriptions:
                result.append(f"> **[Vision — {PROVIDER}]** {descriptions[fig_num]}")

    return "\n".join(result)
