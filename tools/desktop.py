"""Desktop Automation Tool - Controls mouse, keyboard, and applications."""

import os
import subprocess
import webbrowser

import pyautogui
import pyperclip
from pyautogui import FailSafeException

from config.exceptions import ToolExecutionError
from config.logging_config import logger


class DesktopAutomationTool:
    """Handles desktop automation: mouse, keyboard, applications, clipboard."""

    def __init__(self):
        self.confirm_before_destructive = True

    def open_application(self, app_name: str) -> str:
        """Open an installed application.
        
        Args:
            app_name: Name of the application to open (e.g., 'chrome', 'code', 'notepad')
            
        Returns:
            Status message indicating success or failure
        """
        try:
            app_name_lower = app_name.lower()

            # Common application mappings
            app_paths = {
                'chrome': 'chrome',
                'google chrome': 'chrome',
                'firefox': 'firefox',
                'edge': 'msedge',
                'vscode': 'code',
                'visual studio code': 'code',
                'code': 'code',
                'notepad': 'notepad',
                'notepad++': 'notepad++',
                'explorer': 'explorer',
                'file explorer': 'explorer',
                'downloads': 'explorer Downloads',
                'documents': 'explorer Documents',
                'desktop': 'explorer Desktop',
            }

            if app_name_lower in app_paths:
                cmd = app_paths[app_name_lower]
                if 'explorer' in cmd:
                    # Open folders
                    if app_name_lower == 'downloads':
                        webbrowser.open('file:///C:/Users/RoohuNew/Downloads')
                    elif app_name_lower == 'documents':
                        webbrowser.open('file:///C:/Users/RoohuNew/Documents')
                    elif app_name_lower == 'desktop':
                        webbrowser.open('file:///C:/Users/RoohuNew/Desktop')
                    else:
                        subprocess.Popen(cmd, shell=True)
                else:
                    # Open applications
                    subprocess.Popen(cmd, shell=True)
            else:
                # Try to open as a generic application
                subprocess.Popen(app_name, shell=True)

            logger.info("Opened application: %s", app_name)
            return f"Opened: {app_name}"

        except Exception as e:
            logger.exception("Failed to open application: %s", app_name)
            raise ToolExecutionError(f"Failed to open {app_name}: {str(e)}")

    def open_folder(self, path: str) -> str:
        """Open a folder in file explorer.
        
        Args:
            path: Path to the folder to open
            
        Returns:
            Status message indicating success or failure
        """
        try:
            if not os.path.isdir(path):
                raise FileNotFoundError(f"Folder not found: {path}")

            webbrowser.open(f'file:///{os.path.abspath(path)}')
            logger.info("Opened folder: %s", path)
            return f"Opened folder: {path}"

        except Exception as e:
            logger.exception("Failed to open folder: %s", path)
            raise ToolExecutionError(f"Failed to open folder: {str(e)}")

    def mouse_move(self, x: int, y: int) -> str:
        """Move mouse to absolute coordinates.
        
        Args:
            x: X coordinate
            y: Y coordinate
            
        Returns:
            Current mouse position
        """
        try:
            pyautogui.moveTo(x, y)
            logger.info("Mouse moved to: %d, %d", x, y)
            return f"Mouse at ({x}, {y})"

        except FailSafeException:
            raise ToolExecutionError("Mouse moved to fail-safe corner")
        except Exception as e:
            logger.exception("Failed to move mouse")
            raise ToolExecutionError(f"Failed to move mouse: {str(e)}")

    def mouse_click(self, button: str = "left") -> str:
        """Click mouse button.
        
        Args:
            button: Mouse button ('left', 'right', 'middle')
            
        Returns:
            Click status message
        """
        try:
            pyautogui.click(button=button)
            logger.info("Mouse %s clicked", button)
            return f"Clicked {button} button"

        except Exception as e:
            logger.exception("Failed to click mouse")
            raise ToolExecutionError(f"Failed to click: {str(e)}")

    def double_click(self) -> str:
        """Perform double click."""
        try:
            pyautogui.doubleClick()
            logger.info("Double clicked")
            return "Double clicked"

        except Exception as e:
            logger.exception("Failed to double click")
            raise ToolExecutionError(f"Failed to double click: {str(e)}")

    def right_click(self) -> str:
        """Perform right click."""
        try:
            pyautogui.rightClick()
            logger.info("Right clicked")
            return "Right clicked"

        except Exception as e:
            logger.exception("Failed to right click")
            raise ToolExecutionError(f"Failed to right click: {str(e)}")

    def drag_mouse(self, x: int, y: int) -> str:
        """Drag mouse to coordinates.
        
        Args:
            x: Target X coordinate
            y: Target Y coordinate
            
        Returns:
            Drag status message
        """
        try:
            pyautogui.dragTo(x, y)
            logger.info("Dragged mouse to: %d, %d", x, y)
            return f"Dragged to ({x}, {y})"

        except Exception as e:
            logger.exception("Failed to drag mouse")
            raise ToolExecutionError(f"Failed to drag: {str(e)}")

    def scroll(self, amount: int) -> str:
        """Scroll mouse wheel.
        
        Args:
            amount: Scroll amount (positive = up, negative = down)
            
        Returns:
            Scroll status message
        """
        try:
            pyautogui.scroll(amount)
            direction = "up" if amount > 0 else "down"
            logger.info("Scrolled %s by %d", direction, abs(amount))
            return f"Scrolled {direction} by {abs(amount)}"

        except Exception as e:
            logger.exception("Failed to scroll")
            raise ToolExecutionError(f"Failed to scroll: {str(e)}")

    def keyboard_type(self, text: str) -> str:
        """Type text using keyboard.
        
        Args:
            text: Text to type
            
        Returns:
            Type status message
        """
        try:
            pyautogui.write(text)
            logger.info("Typed: %s", text[:50])
            return f"Typed: {text[:50]}"

        except Exception as e:
            logger.exception("Failed to type")
            raise ToolExecutionError(f"Failed to type: {str(e)}")

    def press_key(self, key: str) -> str:
        """Press a single keyboard key.
        
        Args:
            key: Key to press (e.g., 'enter', 'esc', 'space', 'f5')
            
        Returns:
            Press status message
        """
        try:
            pyautogui.press(key)
            logger.info("Pressed key: %s", key)
            return f"Pressed: {key}"

        except Exception as e:
            logger.exception("Failed to press key: %s", key)
            raise ToolExecutionError(f"Failed to press {key}: {str(e)}")

    def hotkey(self, *keys: str) -> str:
        """Press keyboard hotkey combination.
        
        Args:
            *keys: Keys to combine (e.g., 'ctrl', 'c' or 'alt', 'f4')
            
        Returns:
            Hotkey status message
        """
        try:
            pyautogui.hotkey(*keys)
            logger.info("Pressed hotkey: %s", '+'.join(keys))
            return f"Hotkey: {'+'.join(keys)}"

        except Exception as e:
            logger.exception("Failed to press hotkey")
            raise ToolExecutionError(f"Failed to press hotkey: {str(e)}")

    def copy(self, text: str) -> str:
        """Copy text to clipboard.
        
        Args:
            text: Text to copy
            
        Returns:
            Clipboard status message
        """
        try:
            pyperclip.copy(text)
            logger.info("Copied to clipboard: %s", text[:50])
            return f"Copied to clipboard: {text[:50]}"

        except Exception as e:
            logger.exception("Failed to copy to clipboard")
            raise ToolExecutionError(f"Failed to copy: {str(e)}")

    def paste(self) -> str:
        """Paste clipboard content.
        
        Returns:
            Paste status message
        """
        try:
            content = pyperclip.paste()
            pyautogui.hotkey('ctrl', 'v')
            logger.info("Pasted from clipboard")
            return f"Pasted: {content[:50]}"

        except Exception as e:
            logger.exception("Failed to paste from clipboard")
            raise ToolExecutionError(f"Failed to paste: {str(e)}")

    def get_clipboard(self) -> str:
        """Get clipboard content.
        
        Returns:
            Current clipboard content
        """
        try:
            content = pyperclip.paste()
            logger.info("Retrieved clipboard content")
            return f"Clipboard: {content}"

        except Exception as e:
            logger.exception("Failed to read clipboard")
            raise ToolExecutionError(f"Failed to read clipboard: {str(e)}")


desktop_tool = DesktopAutomationTool()


# Convenience functions for tool manager
def open_application(app_name: str) -> str:
    """Open an application."""
    return desktop_tool.open_application(app_name)


def open_folder(path: str) -> str:
    """Open a folder."""
    return desktop_tool.open_folder(path)


def mouse_move(x: int, y: int) -> str:
    """Move mouse to coordinates."""
    return desktop_tool.mouse_move(x, y)


def mouse_click(button: str = "left") -> str:
    """Click mouse button."""
    return desktop_tool.mouse_click(button)


def double_click() -> str:
    """Double click."""
    return desktop_tool.double_click()


def right_click() -> str:
    """Right click."""
    return desktop_tool.right_click()


def scroll(amount: int) -> str:
    """Scroll mouse wheel."""
    return desktop_tool.scroll(amount)


def keyboard_type(text: str) -> str:
    """Type text."""
    return desktop_tool.keyboard_type(text)


def press_key(key: str) -> str:
    """Press key."""
    return desktop_tool.press_key(key)


def hotkey(*keys: str) -> str:
    """Press hotkey combination."""
    return desktop_tool.hotkey(*keys)


def copy(text: str) -> str:
    """Copy text to clipboard."""
    return desktop_tool.copy(text)


def paste() -> str:
    """Paste from clipboard."""
    return desktop_tool.paste()


def get_clipboard() -> str:
    """Get clipboard content."""
    return desktop_tool.get_clipboard()


def drag_mouse(x: int, y: int) -> str:
    """Drag mouse to coordinates."""
    return desktop_tool.drag_mouse(x, y)
