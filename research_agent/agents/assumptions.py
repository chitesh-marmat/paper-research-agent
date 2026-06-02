from research_agent.agents._client import call_claude
from research_agent.prompts.templates import assumptions_prompt

_SYSTEM = (
    "You are a critical reviewer at a top ML/systems venue. You are skilled at identifying both "
    "stated and unstated assumptions in research papers, and assessing what breaks when they fail. "
    "Be thorough and precise."
)


def find_assumptions(paper_markdown: str, deep: bool = False) -> str:
    return call_claude(
        paper_markdown=paper_markdown,
        system_prompt=_SYSTEM,
        user_prompt=assumptions_prompt(),
        deep=deep,
    )
