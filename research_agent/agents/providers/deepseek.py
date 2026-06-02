"""DeepSeek provider — uses OpenAI-compatible API. No vision support on standard models."""

from openai import OpenAI

from research_agent.config import DEEPSEEK_API_KEY, get_model
from research_agent.user_profile import USER_PROFILE

_BASE_URL = "https://api.deepseek.com"


def _client() -> OpenAI:
    if not DEEPSEEK_API_KEY:
        raise RuntimeError("DEEPSEEK_API_KEY not set in .env")
    return OpenAI(api_key=DEEPSEEK_API_KEY, base_url=_BASE_URL)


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
    # Standard DeepSeek models (deepseek-chat, deepseek-reasoner) do not support vision.
    return ""
