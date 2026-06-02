from research_agent.agents._client import call_claude
from research_agent.prompts.templates import project_guide_prompt

_SYSTEM = (
    "You are an experienced ML engineer who helps students go from paper to working code. "
    "You produce concrete, actionable project guides — not vague suggestions. Every step is specific. "
    "If the paper is missing details, flag it explicitly rather than guessing."
)


def generate_project_guide(paper_markdown: str, deep: bool = False) -> str:
    return call_claude(
        paper_markdown=paper_markdown,
        system_prompt=_SYSTEM,
        user_prompt=project_guide_prompt(),
        deep=deep,
    )
