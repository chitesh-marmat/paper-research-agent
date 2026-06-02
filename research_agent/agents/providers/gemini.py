"""Google Gemini provider — uses the current google-genai SDK. Full vision support."""

import base64
from google import genai
from google.genai import types

from research_agent.config import GEMINI_API_KEY, get_model
from research_agent.user_profile import USER_PROFILE

_VISION_PROMPT = (
    "This is a figure from a research paper. In 2–3 sentences state: "
    "the type of visualization, what it shows, and the key result or pattern visible."
)


_client_instance: genai.Client | None = None

def _client() -> genai.Client:
    global _client_instance
    if _client_instance is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY not set in .env")
        _client_instance = genai.Client(api_key=GEMINI_API_KEY)
    return _client_instance


def call(paper_markdown: str, system_prompt: str, user_prompt: str, deep: bool = False) -> str:
    full_system = USER_PROFILE.strip() + "\n\n" + system_prompt
    response = _client().models.generate_content(
        model=get_model(deep),
        contents=f"Here is the full text of the research paper:\n\n{paper_markdown}\n\n{user_prompt}",
        config=types.GenerateContentConfig(
            system_instruction=full_system,
            max_output_tokens=4096,
        ),
    )
    return response.text


def describe_image(image_bytes: bytes, ext: str) -> str:
    mime = "image/jpeg" if ext == "jpeg" else "image/png"
    image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime)
    response = _client().models.generate_content(
        model="gemini-2.0-flash",
        contents=[image_part, _VISION_PROMPT],
        config=types.GenerateContentConfig(max_output_tokens=150),
    )
    return response.text.strip()
