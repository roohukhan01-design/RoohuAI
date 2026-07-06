"""Tests for tool manager."""

import pytest

from config.exceptions import SecurityError
from tools.python_executor import execute_python
from tools.tool_manager import execute


class TestToolManager:
    """Test cases for tool manager functions."""

    def test_execute_python_explicit(self):
        """Test explicit 'run python' command."""
        result = execute("run python\nprint(42)")
        assert "STDOUT" in result
        assert "42" in result
        assert "Return Code" in result
        assert "0" in result

    def test_execute_python_explicit_execute(self):
        """Test explicit 'execute python' command."""
        result = execute("execute python\nx = 2 + 2\nprint(x)")
        assert "STDOUT" in result
        assert "4" in result
        assert "Return Code" in result
        assert "0" in result

    def test_execute_search_explicit(self):
        """Test explicit search command."""
        result = execute("search python tutorials")
        assert "Web search is not configured" in result

    def test_execute_search_keywords(self):
        """Test search via keywords."""
        result = execute("latest ai news")
        assert "Web search is not configured" in result

    def test_execute_file_read(self):
        """Test file read tool."""
        result = execute("read file test.txt")
        assert "File reading tool selected" in result or "Tool Manager" in result

    def test_execute_image_generation(self):
        """Test image generation tool."""
        result = execute("generate image logo")
        assert "Image generation tool selected" in result

    def test_execute_normal_chat_returns_none(self):
        """Test that normal chat returns None."""
        result = execute("hello there")
        assert result is None

    def test_execute_calculate_returns_none(self):
        """Test that 'calculate' keyword no longer triggers python (only explicit)."""
        result = execute("calculate 5 * 5")
        assert result is None


class TestPythonExecutor:
    """Test cases for python executor."""

    def test_execute_safe_code(self):
        """Test executing safe Python code."""
        result = execute_python("print('hello')")
        assert "STDOUT" in result
        assert "hello" in result
        assert "Return Code" in result
        assert "0" in result

    def test_execute_unsafe_import_os(self):
        """Test that import os is blocked."""
        with pytest.raises(SecurityError):
            execute_python("import os\nprint(os.getcwd())")

    def test_execute_unsafe_subprocess(self):
        """Test that subprocess is blocked."""
        with pytest.raises(SecurityError):
            execute_python("import subprocess\nsubprocess.run(['echo', 'hi'])")

    def test_execute_unsafe_open_write(self):
        """Test that open with write is blocked."""
        with pytest.raises(SecurityError):
            execute_python('open("test.txt", "w").write("hi")')

    def test_execute_eval_blocked(self):
        """Test that eval is blocked."""
        with pytest.raises(SecurityError):
            execute_python("eval('1+1')")

    def test_execute_exec_blocked(self):
        """Test that exec is blocked."""
        with pytest.raises(SecurityError):
            execute_python("exec('print(1)')")
