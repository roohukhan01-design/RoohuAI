"""Secure Python code executor for Roohu AI."""

import os
import subprocess
import tempfile

from config.exceptions import SecurityError, ToolExecutionError
from config.logging_config import logger

DENY_LIST: list[str] = [
    "import os",
    "import subprocess",
    "import shutil",
    "import socket",
    "import requests",
    "import urllib",
    "import sys",
    "import importlib",
    "import pkgutil",
    "from os",
    "from subprocess",
    "from shutil",
    "from sys",
    "os.remove",
    "shutil.rmtree",
    "subprocess.Popen",
    "subprocess.run",
    "eval(",
    "exec(",
    'open("',
    "open('",
    "__import__",
    "getattr",
    "setattr",
    "delattr",
    "globals(",
    "locals(",
    "vars(",
]


def _is_safe(code: str) -> bool:
    """Check if code contains any blocked patterns.

    Args:
        code: Python code to check.

    Returns:
        True if code is safe, False otherwise.
    """
    for pattern in DENY_LIST:
        if pattern in code:
            logger.warning("Unsafe pattern detected: %s", pattern)
            return False
    return True


def execute_python(code: str) -> str:
    """Execute Python code securely in a subprocess.

    Args:
        code: Python code to execute.

    Returns:
        Formatted output with STDOUT, STDERR, and return code.

    Raises:
        SecurityError: If unsafe code is detected.
        ToolExecutionError: If execution fails unexpectedly.
    """
    if not _is_safe(code):
        raise SecurityError("Unsafe code detected.")

    temp_file: str | None = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(code)
            temp_file = f.name

        logger.debug("Executing Python code in %s", temp_file)

        result = subprocess.run(
            ["python", temp_file],
            capture_output=True,
            text=True,
            timeout=10,
        )

        stdout = result.stdout.strip()
        stderr = result.stderr.strip()
        return_code = result.returncode

        output = [
            "STDOUT",
            "",
            stdout if stdout else "None",
            "",
            "STDERR",
            "",
            stderr if stderr else "None",
            "",
            "Return Code",
            "",
            str(return_code),
        ]

        logger.info("Python execution completed with return code %d", return_code)
        return "\n".join(output)

    except subprocess.TimeoutExpired:
        logger.warning("Python execution timed out after 10 seconds")
        return "STDOUT\n\nNone\n\nSTDERR\n\nTimeout after 10 seconds\n\nReturn Code\n\n-1"
    except Exception as e:
        logger.exception("Python execution failed")
        raise ToolExecutionError(f"Execution failed: {e}") from e
    finally:
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except OSError:
                pass
