import re
from dataclasses import dataclass


@dataclass
class Section:
    name: str
    content: str


# Matches markdown headers:  ## Introduction
_MARKDOWN_HEADER = re.compile(r"^(#{1,3})\s+(.+)")

# Matches numbered academic headers at the start of a line:
#   1 Introduction
#   2.1 Related Work
#   3.1.2 Architecture Overview
# Must be a short line (≤80 chars) that isn't a pure page number or figure label
_NUMBERED_HEADER = re.compile(
    r"^(\d+(?:\.\d+){0,2})\s+([A-Z][A-Za-z0-9 :&/\-]{2,70})$"
)

# Standalone keywords that are top-level section names
_KEYWORD_HEADER = re.compile(
    r"^(Abstract|Introduction|Conclusion(?:s)?|References|Appendix|"
    r"Related\s+Work|Background|Preliminaries|Methodology|Experiments?|"
    r"Results?|Discussion|Summary|Acknowledgements?)$",
    re.IGNORECASE,
)


def _is_header(line: str) -> tuple[bool, str]:
    """Return (is_header, section_name) for a line."""
    stripped = line.strip()
    m = _MARKDOWN_HEADER.match(stripped)
    if m:
        return True, m.group(2).strip()
    m = _NUMBERED_HEADER.match(stripped)
    if m:
        return True, stripped
    m = _KEYWORD_HEADER.match(stripped)
    if m:
        return True, stripped
    return False, ""


def detect_sections(markdown_text: str) -> list[Section]:
    """
    Split paper markdown into named sections.
    Handles both markdown `#` headers and numbered academic section headers
    (e.g. '1 Introduction', '2.3 Architecture').
    Falls back to a single 'body' section if nothing is detected.
    """
    lines = markdown_text.splitlines()
    sections: list[Section] = []
    current_name = "header"
    current_lines: list[str] = []

    for line in lines:
        is_hdr, name = _is_header(line)
        if is_hdr:
            if current_lines:
                sections.append(Section(name=current_name, content="\n".join(current_lines).strip()))
            current_name = name
            current_lines = [line]
        else:
            current_lines.append(line)

    if current_lines:
        sections.append(Section(name=current_name, content="\n".join(current_lines).strip()))

    if len(sections) <= 1:
        return [Section(name="body", content=markdown_text)]

    return sections


def get_section_names(sections: list[Section]) -> list[str]:
    return [s.name for s in sections]


def sections_to_text(sections: list[Section]) -> str:
    return "\n\n".join(f"## {s.name}\n\n{s.content}" for s in sections)
