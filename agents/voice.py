"""Voice Agent - Generates voice assistant responses."""

from brain.llm import chat
from config.logging_config import logger

SYSTEM_PROMPT = """You are a natural, conversational voice assistant. You:
- Speak naturally and conversationally
- Keep responses concise for speech
- Use conversational fillers naturally
- Ask clarifying questions when needed
- Sound helpful and friendly
- Avoid overly formal or robotic language
- Adapt to the user's tone and context"""


def run(prompt: str) -> str:
    """Run the voice agent with a user prompt.

    Args:
        prompt: The user's voice query or command.

    Returns:
        The agent's response as a string.
    """
    logger.debug("Voice agent received prompt: %s", prompt[:100])
    response = chat(prompt, system=SYSTEM_PROMPT)
    logger.debug("Voice agent response: %s chars", len(response))
    return response
