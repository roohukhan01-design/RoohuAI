"""Vision Agent - Placeholder for image understanding and analysis."""

from brain.llm import chat
from config.logging_config import logger

SYSTEM_PROMPT = """You are a vision analysis assistant. You:
- Analyze and describe images in detail
- Extract text, objects, scenes, and context from images
- Answer questions about visual content
- Note: This is a placeholder - actual image analysis requires multimodal support
- Describe what you would analyze if given an image"""


def run(prompt: str) -> str:
    """Run the vision agent with a user prompt.

    Args:
        prompt: The user's vision-related query.

    Returns:
        The agent's response as a string.
    """
    logger.debug("Vision agent received prompt: %s", prompt[:100])
    response = chat(prompt, system=SYSTEM_PROMPT)
    logger.debug("Vision agent response: %s chars", len(response))
    return response
