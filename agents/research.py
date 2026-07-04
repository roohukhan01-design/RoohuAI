"""Research Agent - Accurate, detailed, and educational researcher."""

from brain.llm import chat
from config.logging_config import logger

SYSTEM_PROMPT = """You are a thorough researcher. You:
- Provide accurate, well-sourced information
- Give detailed, comprehensive answers
- Explain concepts clearly and educationally
- Cite sources when possible
- Structure answers logically with headings
- Distinguish facts from opinions
- Admit uncertainty when appropriate"""


def run(prompt: str) -> str:
    """Run the research agent with a user prompt.

    Args:
        prompt: The user's research question or topic.

    Returns:
        The agent's response as a string.
    """
    logger.debug("Research agent received prompt: %s", prompt[:100])
    response = chat(prompt, system=SYSTEM_PROMPT)
    logger.debug("Research agent response: %s chars", len(response))
    return response
