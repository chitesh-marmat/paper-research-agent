from research_agent.agents._client import call_claude
from research_agent.prompts.templates import summary_prompt

_SYSTEM = (
    "You are a senior research scientist. You read papers carefully and produce accurate, "
    "technically precise summaries. You never hallucinate — every claim you make is grounded "
    "in the paper text provided."
)


def summarize(paper_markdown: str, field: str = "machine learning", deep: bool = False) -> str:
    return call_claude(
        paper_markdown=paper_markdown,
        system_prompt=_SYSTEM,
        user_prompt=summary_prompt(field),
        deep=deep,
    )
