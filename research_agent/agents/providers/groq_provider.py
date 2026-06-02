"""Groq provider — fast inference via Llama models. Vision via llama-3.2-vision."""

import base64
from groq import Groq

from research_agent.config import GROQ_API_KEY, get_model
from research_agent.user_profile import USER_PROFILE

_VISION_MODEL = "llama-3.2-11b-vision-preview"


_client_instance: Groq | None = None

def _client() -> Groq:
    global _client_instance
    if _client_instance is None:
        if not GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY not set in .env")
        _client_instance = Groq(api_key=GROQ_API_KEY)
    return _client_instance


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
        model=_VISION_MODEL,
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
