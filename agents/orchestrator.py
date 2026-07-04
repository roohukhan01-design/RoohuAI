"""Multi-Agent Orchestrator for Roohu AI - Executes multiple agents in sequence."""

from collections.abc import Callable
from typing import Any

from agents.coding import run as coding_run
from agents.image import run as image_run
from agents.planner import run as planner_run
from agents.research import run as research_run
from agents.social import run as social_run
from agents.video import run as video_run
from agents.vision import run as vision_run
from agents.voice import run as voice_run
from config.logging_config import logger

AgentFunc = Callable[[str], str]

AGENT_MAP: dict[str, AgentFunc] = {
    "Coding Agent": coding_run,
    "Research Agent": research_run,
    "Image Agent": image_run,
    "Planner Agent": planner_run,
    "Video Agent": video_run,
    "Social Agent": social_run,
    "Voice Agent": voice_run,
    "Vision Agent": vision_run,
}


def execute(plan: dict[str, Any], user_input: str) -> str:
    """Execute multiple agents in sequence based on the plan.

    Args:
        plan: Dictionary with goal, steps, and agents.
        user_input: The original user request.

    Returns:
        Combined formatted response from all agents.

    Raises:
        OrchestrationError: If orchestration fails.
    """
    agents = plan.get("agents", [])
    if not agents:
        logger.warning("No agents specified in plan")
        return "No agents specified in plan."

    logger.info("Starting multi-agent orchestration with %d agents: %s", len(agents), agents)

    sections: list[str] = []
    previous_outputs: list[tuple[str, str]] = []

    for i, agent_name in enumerate(agents):
        agent_func = AGENT_MAP.get(agent_name)
        if not agent_func:
            msg = f"Unknown agent: {agent_name}"
            logger.warning(msg)
            sections.append(f"==========\n{agent_name}\n==========\n\n{msg}")
            continue

        # Build context from previous agents
        context = user_input
        if previous_outputs:
            context = f"{user_input}\n\nPrevious agent outputs:\n" + "\n\n".join(
                f"[{agent}] {output}" for agent, output in previous_outputs
            )

        logger.info("Executing agent %d/%d: %s", i + 1, len(agents), agent_name)

        try:
            output = agent_func(context)
            logger.info("Agent %s completed successfully (%d chars)", agent_name, len(output))
        except Exception as e:
            logger.exception("Agent %s failed", agent_name)
            output = f"Error: {str(e)}"

        sections.append(f"==========\n{agent_name}\n==========\n\n{output}")
        previous_outputs.append((agent_name, output))

    # Add summary
    summary = _generate_summary(plan, previous_outputs)
    sections.append(f"==========\nSUMMARY\n==========\n\n{summary}")

    logger.info("Multi-agent orchestration completed")
    return "\n\n".join(sections)


def _generate_summary(plan: dict[str, Any], outputs: list[tuple[str, str]]) -> str:
    """Generate a collaboration summary.

    Args:
        plan: The execution plan.
        outputs: List of (agent_name, output) tuples.

    Returns:
        Formatted summary string.
    """
    goal = plan.get("goal", "Unknown goal")
    agents = plan.get("agents", [])
    steps = plan.get("steps", [])

    lines: list[str] = [
        f"Goal: {goal}",
        "",
        f"Agents executed: {', '.join(agents)}",
        "",
        "Steps completed:",
    ]

    for i, step in enumerate(steps, 1):
        lines.append(f"  {i}. {step}")

    lines.extend([
        "",
        f"Total agents: {len(agents)}",
        f"Successful outputs: {len([o for _, o in outputs if not o.startswith('Error:')])}",
    ])

    return "\n".join(lines)
