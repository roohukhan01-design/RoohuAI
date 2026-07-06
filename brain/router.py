"""Router module for agent selection."""

__all__ = ["manager_run"]


def manager_run(user_input: str) -> str:
    from agents.manager import run as _run
    return _run(user_input)
