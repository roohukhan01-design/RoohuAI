"""Terminal Tool - Execute safe terminal commands with blocking of dangerous commands."""

import os
import shlex
import subprocess
from typing import Any

from config.exceptions import ToolExecutionError
from config.logging_config import logger


class TerminalTool:
    """Handles safe terminal command execution."""

    # Blocked dangerous commands
    BLOCKED_COMMANDS = {
        # System destructive
        'format', 'del /f', 'rm -rf', 'shutdown', 'reboot', 'taskkill /f',
        # Registry/system modification
        'reg delete', 'diskpart',
        # Network attacks (if curl/wget security policy blocks)
        'curl', 'wget'
    }

    # Safe commands that require no arguments or safe arguments
    SAFE_COMMANDS = {
        # Development
        'python': ['-m', '--version', '-c', '--help'],
        'pip': ['install', 'list', 'show', '--version', '--help'],
        # Version control
        'git': ['status', 'log', 'diff', 'clone', 'pull', 'push', 'branch', '--version', '--help'],
        # File system (safe operations)
        'dir': [],  # Windows
        'ls': ['-l', '-a', '-la', '-lh'],  # Unix/Linux/macOS
        'cd': [],  # Change directory
        'pwd': [],  # Print working directory
        'mkdir': [],  # Create directory
        # General utilities
        'echo': [],
        'date': [],
        'time': [],
        'whoami': [],
        'hostname': [],
        'ipconfig': [],  # Windows network
        'ifconfig': [],  # Unix network
        'ping': ['-n', '-c'],  # Limited ping
        'cls': [],  # Clear screen (Windows)
        'clear': [],  # Clear screen (Unix)
        'help': [],  # Help command
        'ver': [],  # Windows version
        'systeminfo': [],  # Windows system info
        'df': ['-h'],  # Disk free
        'du': ['-h'],  # Disk usage
    }

    def __init__(self):
        self.allow_args = True  # Whether to allow command arguments

    def _is_command_allowed(self, command: str) -> bool:
        """Check if a command is allowed to run.
        
        Args:
            command: The command to check
            
        Returns:
            True if command is allowed, False otherwise
        """
        # Normalize command
        cmd_parts = shlex.split(command.lower())
        if not cmd_parts:
            return False

        base_cmd = cmd_parts[0]

        # Check if command is blocked
        for blocked in self.BLOCKED_COMMANDS:
            if base_cmd in blocked.lower():
                return False

        # If we have a whitelist, check if it's in safe commands
        if self.SAFE_COMMANDS:
            return base_cmd in self.SAFE_COMMANDS

        # Otherwise allow if not blocked (more permissive)
        return True

    def execute(self, command: str) -> dict[str, Any]:
        """Execute a terminal command safely.
        
        Args:
            command: The terminal command to execute
            
        Returns:
            Dictionary with stdout, stderr, and returncode
            
        Raises:
            ToolExecutionError: If command is blocked or execution fails
        """
        command = command.strip()
        if not command:
            raise ToolExecutionError("Empty command provided")

        # Check if command is allowed
        if not self._is_command_allowed(command):
            raise ToolExecutionError(f"Blocked dangerous command: {command}")

        try:
            # Execute command
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,  # 30 second timeout
                cwd=os.getcwd()
            )

            logger.info("Executed command: %s (exit code: %d)", command, result.returncode)

            return {
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode
            }

        except subprocess.TimeoutExpired:
            logger.error("Command timed out: %s", command)
            raise ToolExecutionError(f"Command timed out after 30 seconds: {command}")
        except Exception as e:
            logger.exception("Failed to execute command: %s", command)
            raise ToolExecutionError(f"Failed to execute command: {str(e)}")


terminal_tool = TerminalTool()


# Convenience function for tool manager
def execute_terminal(command: str) -> str:
    """Execute a terminal command and return formatted output.
    
    Args:
        command: The terminal command to execute
        
    Returns:
        Formatted string with command output
    """
    result = terminal_tool.execute(command)

    output_parts = []
    if result['stdout'].strip():
        output_parts.append(f"STDOUT:\n{result['stdout']}")
    if result['stderr'].strip():
        output_parts.append(f"STDERR:\n{result['stderr']}")
    output_parts.append(f"EXIT CODE: {result['returncode']}")

    return "\n\n".join(output_parts) if output_parts else "Command executed successfully (no output)"
