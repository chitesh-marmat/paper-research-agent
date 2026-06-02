"""Anthropic Claude provider — supports prompt caching and vision."""

import base64
import anthropic

from research_agent.config import ANTHROPIC_API_KEY, get_model
from research_agent.user_profile import USER_PROFILE


def _client() -> anthropic.Anthropic:
    if not ANTHROPIC_API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY not set in .env")
    return anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def call(paper_markdown: str, system_prompt: str, user_prompt: str, deep: bool = False) -> str:
    """Text generation with prompt caching on the paper content."""
    full_system = USER_PROFILE.strip() + "\n\n" + system_prompt
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": f"Here is the full text of the research paper:\n\n{paper_markdown}",
                    "cache_control": {"type": "ephemeral"},
                },
                {"type": "text", "text": user_prompt},
            ],
        }
    ]
    response = _client().messages.create(
        model=get_model(deep),
        max_tokens=4096,
        system=full_system,
        messages=messages,
        extra_headers={"anthropic-beta": "prompt-caching-2024-07-31"},
    )
    return response.content[0].text


def describe_image(image_bytes: bytes, ext: str) -> str:
    """Send a single image to Claude Vision and return a short description."""
    b64 = base64.standard_b64encode(image_bytes).decode()
    media_type = "image/jpeg" if ext == "jpeg" else "image/png"
    response = _client().messages.create(
        model=get_model(deep=False),
        max_tokens=150,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": b64}},
                    {"type": "text", "text": (
                        "This is a figure from a research paper. In 2–3 sentences state: "
                        "the type of visualization, what it shows, and the key result or pattern visible."
                    )},
                ],
            }
        ],
    )
    return response.content[0].text.strip()
