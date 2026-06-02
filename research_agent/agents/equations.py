from research_agent.agents._client import call_claude
from research_agent.prompts.templates import equations_prompt

_SYSTEM = (
    "You are a mathematician and ML researcher. You explain equations rigorously but accessibly. "
    "You define every symbol and explain the role each equation plays in the paper's argument. "
    "You never invent equations — only explain what is present in the paper text."
)


def explain_equations(paper_markdown: str, deep: bool = False) -> str:
    return call_claude(
        paper_markdown=paper_markdown,
        system_prompt=_SYSTEM,
        user_prompt=equations_prompt(),
        deep=deep,
    )
