"""Router module for agent selection.

This module handles routing logic to determine which specialized
agent should handle a given user request.
"""

from agents.manager import run as manager_run

__all__ = ["manager_run"]
