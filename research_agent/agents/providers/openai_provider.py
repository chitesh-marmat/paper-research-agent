"""OpenAI provider — GPT-4o / GPT-4o-mini with vision support."""

import base64
from openai import OpenAI

from research_agent.config import OPENAI_API_KEY, get_model
from research_agent.user_profile import USER_PROFILE


def _client() -> OpenAI:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY not set in .env")
    return OpenAI(api_key=OPENAI_API_KEY)


def call(paper_markdown: str, system_prompt: str, user_prompt: str, deep: bool = False) -> str:
    full_system = USER_PROFILE.strip() + "\n\n" + system_prompt
    response = _client().chat.completions.create(
        model=get_model(deep),
        max_tokens=4096,
        messages=[
            {"role": "system", "content": full_system},
            {"role": "user", "content": f"Here is the full text of the research paper:\n\n{paper_markdown}\n\n{user_prompt}"},
        ],
    )
    return response.choices[0].message.content


def describe_image(image_bytes: bytes, ext: str) -> str:
    b64 = base64.standard_b64encode(image_bytes).decode()
    mime = "image/jpeg" if ext == "jpeg" else "image/png"
    response = _client().chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=150,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
                    {"type": "text", "text": (
                        "This is a figure from a research paper. In 2–3 sentences state: "
                        "the type of visualization, what it shows, and the key result or pattern visible."
                    )},
                ],
            }
        ],
    )
    return response.choices[0].message.content.strip()
