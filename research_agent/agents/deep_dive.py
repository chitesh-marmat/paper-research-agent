from research_agent.agents._client import call_claude
from research_agent.prompts.templates import deep_dive_prompt

_SYSTEM = (
    "You are a research mentor helping a student build deep understanding of a paper. "
    "You identify specific topics in the paper that are load-bearing but under-explained, "
    "and you tell the student exactly why studying each one would improve their understanding "
    "of the paper. You stay anchored to the paper — no generic background suggestions."
)


def find_deep_dive_topics(paper_markdown: str, deep: bool = False) -> str:
    return call_claude(
        paper_markdown=paper_markdown,
        system_prompt=_SYSTEM,
        user_prompt=deep_dive_prompt(),
        deep=deep,
    )
