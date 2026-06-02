"""
Provider router — all agents call functions here.
Switch providers by setting PROVIDER in .env (claude / openai / gemini / groq / deepseek).
"""

from research_agent.config import PROVIDER, PROVIDER_HAS_VISION


def _get_provider():
    if PROVIDER == "claude":
        from research_agent.agents.providers import claude as p
    elif PROVIDER == "openai":
        from research_agent.agents.providers import openai_provider as p
    elif PROVIDER == "gemini":
        from research_agent.agents.providers import gemini as p
    elif PROVIDER == "groq":
        from research_agent.agents.providers import groq_provider as p
    elif PROVIDER == "deepseek":
        from research_agent.agents.providers import deepseek as p
    else:
        raise ValueError(
            f"Unknown provider '{PROVIDER}'. "
            "Choose one of: claude, openai, gemini, groq, deepseek"
        )
    return p


def call_claude(
    paper_markdown: str,
    system_prompt: str,
    user_prompt: str,
    deep: bool = False,
) -> str:
    """Main text generation call — used by all analysis agents."""
    return _get_provider().call(paper_markdown, system_prompt, user_prompt, deep)


def vision_call(image_bytes: bytes, ext: str) -> str:
    """
    Send an image to the active provider's vision API.
    Returns empty string if the provider does not support vision.
    """
    if not PROVIDER_HAS_VISION.get(PROVIDER, False):
        return ""
    return _get_provider().describe_image(image_bytes, ext)


