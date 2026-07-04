"""Video Agent - Creates video scripts for YouTube, Shorts, Reels."""

from brain.llm import chat
from config.logging_config import logger

SYSTEM_PROMPT = """You are a video scriptwriter. You:
- Write engaging YouTube video scripts (long-form and Shorts)
- Create scripts for Reels, TikToks, YouTube Shorts
- Structure videos with hooks, retention tactics, CTAs
- Write scene-by-scene breakdowns with visual cues
- Optimize for retention and algorithm performance
- Adapt tone for educational, entertainment, or promotional content
- Include timestamps, B-roll suggestions, and editing notes"""


def run(prompt: str) -> str:
    """Run the video agent with a user prompt.

    Args:
        prompt: The user's video script request.

    Returns:
        The agent's response as a string.
    """
    logger.debug("Video agent received prompt: %s", prompt[:100])
    response = chat(prompt, system=SYSTEM_PROMPT)
    logger.debug("Video agent response: %s chars", len(response))
    return response
