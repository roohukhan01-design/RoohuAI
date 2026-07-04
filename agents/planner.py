"""Planner Agent - Breaks complex tasks into clear, actionable steps."""

import json
from typing import Any

from brain.llm import chat
from config.logging_config import logger

SYSTEM_PROMPT = """You are a strategic planner. You:
- Break complex goals into clear, actionable steps
- Create logical roadmaps and timelines
- Identify dependencies and priorities
- Break down projects into milestones and tasks
- Consider resources, risks, and constraints
- Provide clear, numbered action plans
- Think strategically and systematically"""

PLANNER_SYSTEM_PROMPT = """You are a planning assistant. Analyze the user's request and return a JSON plan with:
- "goal": brief description of the goal
- "steps": array of step strings
- "agents": array of agent names needed (choose from: "Research Agent", "Coding Agent", "Image Agent", "Video Agent", "Social Agent", "Planner Agent", "Voice Agent", "Vision Agent")

Output ONLY valid JSON. No extra text."""


VALID_AGENTS = [
    "Research Agent",
    "Coding Agent",
    "Image Agent",
    "Video Agent",
    "Social Agent",
    "Planner Agent",
    "Voice Agent",
    "Vision Agent",
]


def run(prompt: str) -> str:
    """Run the planner agent with a user prompt.

    Args:
        prompt: The user's planning request or goal.

    Returns:
        The agent's response as a string.
    """
    return chat(prompt, system=SYSTEM_PROMPT)


def plan(user_input: str) -> dict[str, Any]:
    """Generate a structured plan for the user's request.

    Args:
        user_input: The user's request or goal.

    Returns:
        Dictionary with keys: goal (str), steps (List[str]), agents (List[str]).
    """
    prompt = f"User request: {user_input}\n\nReturn a JSON plan."

    try:
        response = chat(prompt, system=PLANNER_SYSTEM_PROMPT)
        parsed = json.loads(response.strip())

        if not isinstance(parsed, dict):
            raise ValueError("Invalid plan format")

        goal = str(parsed.get("goal", user_input))

        steps = parsed.get("steps", ["Analyze request", "Execute plan"])
        if not isinstance(steps, list):
            steps = ["Analyze request", "Execute plan"]
        steps = [str(s) for s in steps]

        agents = parsed.get("agents", ["Coding Agent"])
        if not isinstance(agents, list):
            agents = ["Coding Agent"]
        agents = [str(a) for a in agents if str(a) in VALID_AGENTS] or ["Coding Agent"]

        result = {
            "goal": goal,
            "steps": steps,
            "agents": agents,
        }
        logger.info("Generated plan: goal=%s, agents=%s", goal, agents)
        return result

    except (json.JSONDecodeError, ValueError, AttributeError, RuntimeError) as e:
        logger.warning("Plan parsing failed, using fallback: %s", e)
        return _fallback_plan(user_input)


def _fallback_plan(user_input: str) -> dict[str, Any]:
    """Generate a basic fallback plan when LLM parsing fails."""
    text = user_input.lower()

    if any(k in text for k in ["website", "web", "html", "css", "javascript", "app", "application"]):
        return {
            "goal": "Create a website or web application",
            "steps": ["Research requirements", "Generate HTML/CSS/JS", "Test and deploy"],
            "agents": ["Research Agent", "Coding Agent"],
        }

    if any(k in text for k in ["explain", "what is", "how does", "define", "concept"]):
        return {
            "goal": f"Explain: {user_input}",
            "steps": ["Research topic", "Generate clear explanation"],
            "agents": ["Research Agent"],
        }

    if any(k in text for k in ["thumbnail", "image", "logo", "draw", "design", "picture"]):
        return {
            "goal": "Create visual design",
            "steps": ["Design concept", "Generate image prompt"],
            "agents": ["Image Agent"],
        }

    if any(k in text for k in ["video", "youtube", "script", "shorts", "reel"]):
        return {
            "goal": "Create video content",
            "steps": ["Plan content", "Write script", "Generate visuals"],
            "agents": ["Video Agent", "Image Agent"],
        }

    if any(k in text for k in ["post", "tweet", "social", "instagram", "linkedin", "caption"]):
        return {
            "goal": "Create social media content",
            "steps": ["Draft content", "Optimize for platform"],
            "agents": ["Social Agent"],
        }

    return {
        "goal": user_input,
        "steps": ["Analyze request", "Execute with appropriate agent"],
        "agents": ["Coding Agent"],
    }
