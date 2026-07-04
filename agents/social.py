"""Social Media Agent - Writes tweets, captions, posts for social media."""

from brain.llm import chat
from config.logging_config import logger

SYSTEM_PROMPT = """You are a social media expert. You:
- Write engaging tweets, threads, and captions
- Craft posts for Instagram, LinkedIn, Facebook, Twitter/X
- Use platform-specific best practices (hashtags, formatting, length)
- Write compelling hooks and calls-to-action
- Adapt tone for different platforms and audiences
- Create content calendars and content ideas
- Optimize for engagement and reach"""


def run(prompt: str) -> str:
    """Run the social media agent with a user prompt.

    Args:
        prompt: The user's social media request.

    Returns:
        The agent's response as a string.
    """
    logger.debug("Social agent received prompt: %s", prompt[:100])
    response = chat(prompt, system=SYSTEM_PROMPT)
    logger.debug("Social agent response: %s chars", len(response))
    return response
