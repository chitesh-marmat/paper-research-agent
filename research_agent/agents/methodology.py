from research_agent.agents._client import call_claude
from research_agent.prompts.templates import methodology_prompt

_SYSTEM = (
    "You are a senior research engineer. You decompose papers into their precise methodological steps. "
    "Your breakdowns are technical, numbered, and exact — good enough that someone could use them as "
    "a reference to re-implement the paper. Stay grounded in what the paper says."
)


def explain_methodology(paper_markdown: str, deep: bool = False) -> str:
    return call_claude(
        paper_markdown=paper_markdown,
        system_prompt=_SYSTEM,
        user_prompt=methodology_prompt(),
        deep=deep,
    )
