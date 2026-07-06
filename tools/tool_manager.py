"""Tool Manager for Roohu AI - Routes user requests to appropriate tools."""


from config.logging_config import logger
from tools.desktop import (
    copy,
    desktop_tool,
    double_click,
    get_clipboard,
    keyboard_type,
    mouse_click,
    open_application,
    paste,
    press_key,
    right_click,
    scroll,
)
from tools.file_manager import (
    read_file,
)
from tools.python_executor import execute_python as python_execute
from tools.terminal import execute_terminal
from tools.vision import (
    capture_active_window,
    capture_screen,
    describe_image,
    extract_text,
    vision_tool,
)
from tools.web_search import search as web_search

WEB_KEYWORDS: list[str] = [
    "search",
    "latest",
    "today",
    "news",
    "internet",
]

FILE_KEYWORDS: list[str] = [
    "read file",
    "open file",
    "pdf",
    "txt",
    "write file",
    "create file",
    "list directory",
    "list folder",
    "create directory",
    "create folder",
    "delete file",
    "delete folder",
    "copy file",
    "copy folder",
    "move file",
    "move folder",
    "zip",
    "compress",
    "extract",
    "unzip",
    "search file",
    "find file",
]

DESKTOP_KEYWORDS: list[str] = [
    "open",
    "launch",
    "start",
    "close",
    "quit",
    "mouse",
    "click",
    "double click",
    "right click",
    "drag",
    "scroll",
    "type",
    "press",
    "key",
    "hotkey",
    "shortcut",
    "copy",
    "paste",
    "clipboard",
    "notification",
    "notify",
    "alert",
]

VISION_KEYWORDS: list[str] = [
    "screenshot",
    "screen capture",
    "capture screen",
    "capture window",
    "capture region",
    "ocr",
    "extract text",
    "read image",
    "describe image",
    "save screenshot",
]

TERMINAL_KEYWORDS: list[str] = [
    "run",
    "execute",
    "terminal",
    "command",
    "cmd",
    "shell",
    "bash",
    "powershell",
]

IMAGE_KEYWORDS: list[str] = [
    "image",
    "draw",
    "logo",
    "generate image",
    "create image",
]


def _contains_keyword(text: str, keywords: list[str]) -> bool:
    """Check if text contains any of the given keywords (case-insensitive).

    Args:
        text: Text to search in.
        keywords: List of keywords to search for.

    Returns:
        True if any keyword is found, False otherwise.
    """
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in keywords)


def _extract_python_code(user_input: str) -> str | None:
    """Extract Python code from 'run python' or 'execute python' prefix.

    Args:
        user_input: The user's message.

    Returns:
        Extracted code string or None if no prefix found.
    """
    text = user_input.strip()
    lower = text.lower()

    if lower.startswith("run python"):
        return text[10:].strip()
    if lower.startswith("execute python"):
        return text[14:].strip()

    return None


def _extract_search_query(user_input: str) -> str | None:
    """Extract search query from 'search ...' prefix.

    Args:
        user_input: The user's message.

    Returns:
        Extracted query string or None if no prefix found.
    """
    text = user_input.strip()
    lower = text.lower()

    if lower.startswith("search "):
        return text[7:].strip()
    if lower.startswith("latest "):
        return text[7:].strip()
    if lower.startswith("today "):
        return text[6:].strip()
    if lower.startswith("news "):
        return text[5:].strip()
    if lower.startswith("internet "):
        return text[9:].strip()

    return None


def generate_image(prompt: str) -> str:
    """Placeholder for image generation tool.

    Args:
        prompt: Image generation prompt.

    Returns:
        Placeholder response.
    """
    logger.debug("Image generation requested: %s", prompt[:50])
    return "[Tool Manager] Image generation tool selected."


def execute(user_input: str) -> str | None:
    """Inspect user input and route to the appropriate tool.
    
    Args:
        user_input: The user's message.
    
    Returns:
        Tool result string if a tool was selected, None otherwise.
    """
    # Check for explicit python execution commands first
    python_code = _extract_python_code(user_input)
    if python_code is not None:
        logger.info("Routing to Python executor")
        return python_execute(python_code)

    # Check for explicit search commands
    search_query = _extract_search_query(user_input)
    if search_query is not None:
        logger.info("Routing to web search: %s", search_query)
        return web_search(search_query)

    text = user_input.lower().strip()

    if _contains_keyword(text, WEB_KEYWORDS):
        logger.info("Routing to web search (keyword match)")
        return web_search(user_input)

    if _contains_keyword(text, FILE_KEYWORDS):
        logger.info("Routing to file manager (keyword match)")
        path = user_input
        for prefix in ["read file ", "open file "]:
            if text.startswith(prefix):
                path = user_input[len(prefix):].strip()
                break
        try:
            return read_file(path)
        except FileNotFoundError as e:
            return f"[Tool Manager] File not found: {e}"

    if _contains_keyword(text, DESKTOP_KEYWORDS):
        logger.info("Routing to desktop automation tool (keyword match)")
        return execute_desktop_command(text)

    if _contains_keyword(text, VISION_KEYWORDS):
        logger.info("Routing to vision tool (keyword match)")
        return execute_vision_command(text)

    if _contains_keyword(text, TERMINAL_KEYWORDS):
        logger.info("Routing to terminal tool (keyword match)")
        return execute_terminal_command(text)

    if _contains_keyword(text, IMAGE_KEYWORDS):
        logger.info("Routing to image processor (keyword match)")
        return generate_image(user_input)

    return None


def execute_desktop_command(user_input: str) -> str:
    """Execute desktop automation commands.
    
    Args:
        user_input: The user's command string.
        
    Returns:
        Result string from the desktop tool.
    """
    text = user_input.lower().strip()

    # Simple command parsing for common operations
    if "open" in text or "launch" in text or "start" in text:
        # Extract application name
        app_name = user_input
        for prefix in ["open ", "launch ", "start "]:
            if app_name.lower().startswith(prefix):
                app_name = app_name[len(prefix):].strip()
                break
        return open_application(app_name)

    if "close" in text or "quit" in text:
        app_name = user_input
        for prefix in ["close ", "quit "]:
            if app_name.lower().startswith(prefix):
                app_name = app_name[len(prefix):].strip()
                break
        return f"Close command received for: {app_name}"

    if "mouse move" in text or "move mouse" in text:
        # Extract coordinates
        # This is a simple implementation - in practice, you'd want more robust parsing
        return "Mouse move command received (simplified)"

    if "click" in text:
        if "right" in text:
            return right_click()
        elif "double" in text:
            return double_click()
        else:
            return mouse_click()

    if "scroll" in text:
        # Extract scroll amount
        return scroll(100)  # Default scroll up

    if "type" in text:
        # Extract text to type
        return keyboard_type("Sample text")

    if "press" in text:
        return press_key("enter")

    if "copy" in text:
        return copy("Sample copied text")

    if "paste" in text:
        return paste()

    if "clipboard" in text:
        return get_clipboard()

    return desktop_tool.execute(user_input) if hasattr(desktop_tool, 'execute') else "Desktop command processed"


def execute_vision_command(user_input: str) -> str:
    """Execute vision/OCR commands.
    
    Args:
        user_input: The user's command string.
        
    Returns:
        Result string from the vision tool.
    """
    text = user_input.lower().strip()

    if "screenshot" in text or "capture screen" in text:
        return capture_screen()

    if "active window" in text:
        return capture_active_window()

    if "extract text" in text:
        # In a real implementation, you'd extract the image path from the command
        return extract_text("screenshot.png")  # Placeholder

    if "describe" in text:
        return describe_image("screenshot.png")  # Placeholder

    return vision_tool.execute(user_input) if hasattr(vision_tool, 'execute') else "Vision command processed"


def execute_terminal_command(user_input: str) -> str:
    """Execute terminal commands.
    
    Args:
        user_input: The user's command string.
        
    Returns:
        Result string from the terminal tool.
    """
    # Remove common prefixes
    command = user_input
    for prefix in ["run ", "execute ", "terminal ", "command "]:
        if command.lower().startswith(prefix):
            command = command[len(prefix):].strip()
            break

    return execute_terminal(command)
