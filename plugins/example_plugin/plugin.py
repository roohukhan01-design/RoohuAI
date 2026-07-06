"""Example Plugin - Demonstrates the plugin system."""

from config.logging_config import logger


class Plugin:
    """Example plugin that adds a simple tool."""

    def __init__(self):
        self.name = "example_plugin"
        self.tools = {}

    def initialize(self):
        """Initialize the plugin."""
        logger.info("Example plugin initialized")
        self._register_tools()

    def shutdown(self):
        """Shutdown the plugin."""
        logger.info("Example plugin shutdown")

    def _register_tools(self):
        """Register custom tools."""
        self.tools = {
            "hello": self.hello_tool,
            "calculate": self.calculate_tool,
        }
        logger.info("Example plugin tools registered")

    def hello_tool(self, name: str = "World") -> str:
        """Simple hello tool."""
        return f"Hello, {name}! This is from the example plugin."

    def calculate_tool(self, expression: str) -> str:
        """Simple calculator tool."""
        try:
            # Safe evaluation for basic math
            allowed = set('0123456789+-*/.() ')
            if all(c in allowed for c in expression):
                result = eval(expression)
                return f"Result: {result}"
            return "Invalid expression"
        except Exception as e:
            return f"Error: {e}"

    def get_tools(self) -> dict:
        """Get available tools."""
        return self.tools
