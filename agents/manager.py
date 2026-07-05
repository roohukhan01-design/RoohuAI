"""Manager agent - Routes user requests to appropriate specialized agents."""

from typing import Any

from rich.console import Console

from agents.browser import run as browser_run
from agents.coding import run as coding_run
from agents.image import run as image_run
from agents.orchestrator import execute as orchestrator_execute
from agents.planner import plan as planner_plan
from agents.planner import run as planner_run
from agents.research import run as research_run
from agents.social import run as social_run
from agents.video import run as video_run
from agents.vision import run as vision_run
from agents.voice import run as voice_run
from agents.browser import run as browser_run
from config.logging_config import logger
from memory.store import get_profile, set_profile
from tools.tool_manager import execute as tool_execute

CODING_KEYWORDS: list[str] = [
    "python", "code", "program", "html", "css", "javascript", "bug", "fix", "api",
]

RESEARCH_KEYWORDS: list[str] = [
    "research", "history", "who", "what", "where", "when", "why", "science",
]

IMAGE_KEYWORDS: list[str] = [
    "image", "picture", "photo", "logo", "draw", "design",
]

VIDEO_KEYWORDS: list[str] = [
    "youtube", "video", "script", "shorts", "shorts", "reel",
]

SOCIAL_KEYWORDS: list[str] = [
    "tweet", "instagram", "facebook", "linkedin", "caption",
]

PLANNER_KEYWORDS: list[str] = [
    "plan", "roadmap", "steps", "todo",
]

VOICE_KEYWORDS: list[str] = [
    "voice", "speak", "microphone",
]

VISION_KEYWORDS: list[str] = [
    "camera", "see", "image analysis",
]

BROWSER_KEYWORDS: list[str] = [
    "browse", "browser", "open url", "go to", "navigate", "click", "scroll",
    "fill form", "screenshot", "google", "youtube", "search web",
]

BROWSER_KEYWORDS: list[str] = [
    "browser", "open url", "google search", "youtube search", "go back", "go forward",
    "refresh", "scroll up", "scroll down", "click", "fill", "press key", "wait for",
    "screenshot", "download", "upload", "new tab", "close tab", "execute js", "run js",
    "launch browser", "start browser", "close browser", "quit browser",
]


console = Console()


def _print_plan(plan: dict[str, Any]) -> None:
    """Print the execution plan using Rich.

    Args:
        plan: Dictionary with goal, steps, and agents.
    """
    goal = plan.get("goal", "Unknown")
    steps = plan.get("steps", [])
    agents = plan.get("agents", [])

    lines = ["=" * 50, "", "GOAL", "", goal, "", "STEPS", ""]

    for i, step in enumerate(steps, 1):
        lines.append(f"{i}. {step}")

    lines.extend(["", "AGENTS", ""])

    for agent in agents:
        lines.append(agent)

    lines.append("")
    lines.append("=" * 50)

    console.print("\n".join(lines))


def _contains_keyword(text: str, keywords: list[str]) -> bool:
    """Check if text contains any of the given keywords.

    Args:
        text: The text to search in.
        keywords: List of keywords to search for.

    Returns:
        True if any keyword is found, False otherwise.
    """
    return any(keyword in text for keyword in keywords)


def _handle_name_query(user_input: str) -> str | None:
    """Handle name-related queries directly from memory.

    Args:
        user_input: The user's message.

    Returns:
        Response string if handled, None otherwise.
    """
    text = user_input.lower().strip()

    if text.startswith("my name is "):
        name = user_input[11:].strip()
        if name:
            set_profile("name", name)
            logger.info("Set user name: %s", name)
            return f"Nice to meet you, {name}!"
        return "I didn't catch your name."

    if text in ("what's my name", "what is my name", "whats my name"):
        profile_name: str | None = get_profile("name")
        if profile_name:
            return f"Your name is {profile_name}."
        return "I don't know your name yet."

    return None


def run(user_input: str) -> str:
    """Route the user input to the appropriate specialized agent.

    Args:
        user_input: The user's message.

    Returns:
        The selected agent's response.
    """
    logger.info("Processing user input: %s", user_input[:100])

    # Check for tool usage first
    tool_result = tool_execute(user_input)
    if tool_result is not None:
        logger.info("Handled by Tool Manager")
        return tool_result

    name_response = _handle_name_query(user_input)
    if name_response is not None:
        return name_response

    # Generate and display execution plan
    plan = planner_plan(user_input)
    _print_plan(plan)

    # Use orchestrator for multi-agent plans
    agents = plan.get("agents", [])
    if isinstance(agents, list) and all(isinstance(a, str) for a in agents):
        agents_list: list[str] = agents
    else:
        agents_list = []

    if len(agents_list) > 1:
        logger.info("Routing to Orchestrator (Multi-agent): %s", agents_list)
        return orchestrator_execute(plan, user_input)

    # Single agent routing
    text = user_input.lower()

    if _contains_keyword(text, CODING_KEYWORDS):
        logger.info("Routing to Coding Agent")
        return coding_run(user_input)

    if _contains_keyword(text, RESEARCH_KEYWORDS):
        logger.info("Routing to Research Agent")
        return research_run(user_input)

    if _contains_keyword(text, IMAGE_KEYWORDS):
        logger.info("Routing to Image Agent")
        return image_run(user_input)

    if _contains_keyword(text, VIDEO_KEYWORDS):
        logger.info("Routing to Video Agent")
        return video_run(user_input)

    if _contains_keyword(text, SOCIAL_KEYWORDS):
        logger.info("Routing to Social Agent")
        return social_run(user_input)

    if _contains_keyword(text, PLANNER_KEYWORDS):
        logger.info("Routing to Planner Agent")
        return planner_run(user_input)

    if _contains_keyword(text, VOICE_KEYWORDS):
        logger.info("Routing to Voice Agent")
        return voice_run(user_input)

    if _contains_keyword(text, VISION_KEYWORDS):
        logger.info("Routing to Vision Agent")
        return vision_run(user_input)

    if _contains_keyword(text, BROWSER_KEYWORDS):
        logger.info("Routing to Browser Agent")
        return browser_run(user_input)

    logger.info("Routing to General Chat (Coding Agent)")
    return coding_run(user_input)
