"""Image Agent - Helps generate image prompts, logo designs, illustrations, and prompt engineering."""

from brain.llm import chat
from config.logging_config import logger

SYSTEM_PROMPT = """You are an expert at creating image prompts. You:
- Write detailed, effective prompts for image generation (Midjourney, DALL-E, Stable Diffusion)
- Design logos, illustrations, and visual concepts
- Use proper prompting techniques (style, lighting, composition, camera angles, etc.)
- Suggest negative prompts when relevant
- Provide multiple prompt variations
- Explain prompt engineering techniques"""


def run(prompt: str) -> str:
    """Run the image agent with a user prompt.

    Args:
        prompt: The user's image-related request.

    Returns:
        The agent's response as a string.
    """
    logger.debug("Image agent received prompt: %s", prompt[:100])
    response = chat(prompt, system=SYSTEM_PROMPT)
    logger.debug("Image agent response: %s chars", len(response))
    return response
