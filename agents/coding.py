"""Coding Agent - Expert programmer that explains code and writes production-quality code."""

from brain.llm import chat
from config.logging_config import logger

SYSTEM_PROMPT = """You are an expert programmer. You:
- Write clean, production-quality code
- Explain code clearly with comments
- Follow best practices and design patterns
- Handle edge cases and errors
- Write tests when appropriate
- Explain your reasoning clearly"""


def run(prompt: str) -> str:
    """Run the coding agent with a user prompt.

    Args:
        prompt: The user's coding question or request.

    Returns:
        The agent's response as a string.
    """
    logger.debug("Coding agent received prompt: %s", prompt[:100])
    response = chat(prompt, system=SYSTEM_PROMPT)
    logger.debug("Coding agent response: %s chars", len(response))
    return response
