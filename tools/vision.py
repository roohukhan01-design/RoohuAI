"""Screenshot and OCR Tool - Capture screenshots and extract text."""

import os
from datetime import datetime

import pytesseract
from PIL import Image, ImageGrab

from config.exceptions import ToolExecutionError
from config.logging_config import logger

SCREENSHOT_DIR = "outputs/screenshots"


class VisionTool:
    """Handles screenshot capture and OCR text extraction."""

    def __init__(self):
        self.screenshot_dir = SCREENSHOT_DIR
        os.makedirs(self.screenshot_dir, exist_ok=True)

    def capture_screen(self) -> str:
        """Capture full screen.
        
        Returns:
            Path to saved screenshot
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_path = os.path.join(self.screenshot_dir, f"screen_{timestamp}.png")

            screenshot = ImageGrab.grab()
            screenshot.save(screenshot_path)

            logger.info("Captured full screen: %s", screenshot_path)
            return screenshot_path

        except Exception as e:
            logger.exception("Failed to capture screen")
            raise ToolExecutionError(f"Failed to capture screen: {str(e)}")

    def capture_active_window(self) -> str:
        """Capture active window.
        
        Returns:
            Path to saved screenshot
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_path = os.path.join(self.screenshot_dir, f"active_{timestamp}.png")

            # Get active window using pyautogui
            import pyautogui
            screenshot = pyautogui.screenshot()
            screenshot.save(screenshot_path)

            logger.info("Captured active window: %s", screenshot_path)
            return screenshot_path

        except Exception as e:
            logger.exception("Failed to capture active window")
            raise ToolExecutionError(f"Failed to capture active window: {str(e)}")

    def capture_region(self, x: int, y: int, w: int, h: int) -> str:
        """Capture a region of the screen.
        
        Args:
            x: X coordinate of top-left corner
            y: Y coordinate of top-left corner
            w: Width of region
            h: Height of region
            
        Returns:
            Path to saved screenshot
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_path = os.path.join(self.screenshot_dir, f"region_{timestamp}.png")

            screenshot = ImageGrab.grab(bbox=(x, y, x + w, y + h))
            screenshot.save(screenshot_path)

            logger.info("Captured region %dx%d at (%d, %d): %s", w, h, x, y, screenshot_path)
            return screenshot_path

        except Exception as e:
            logger.exception("Failed to capture region")
            raise ToolExecutionError(f"Failed to capture region: {str(e)}")

    def extract_text(self, image_path: str) -> str:
        """Extract text from an image using OCR.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Extracted text
        """
        try:
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image not found: {image_path}")

            # Configure pytesseract for better accuracy
            config = '--oem 3 --psm 6'

            text = pytesseract.image_to_string(Image.open(image_path), config=config)

            logger.info("Extracted text from %s: %d chars", image_path, len(text))
            return text.strip() if text.strip() else "No text found in image"

        except Exception as e:
            logger.exception("Failed to extract text from image")
            raise ToolExecutionError(f"Failed to extract text: {str(e)}")

    def describe_image(self, image_path: str) -> str:
        """Describe an image using basic analysis.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Image description
        """
        try:
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image not found: {image_path}")

            img = Image.open(image_path)
            width, height = img.size
            mode = img.mode

            description = f"Image: {os.path.basename(image_path)}\n"
            description += f"Size: {width}x{height} pixels\n"
            description += f"Mode: {mode}\n"

            # Get dominant colors (basic color analysis)
            if img.mode != 'P':
                img_rgb = img.convert('RGB')
                colors = img_rgb.getcolors(maxcolors=100)
                if colors:
                    most_common = max(colors, key=lambda x: x[0])
                    description += f"Dominant color: RGB{most_common[1]} ({most_common[0]} occurrences)\n"

            logger.info("Described image: %s", image_path)
            return description

        except Exception as e:
            logger.exception("Failed to describe image")
            raise ToolExecutionError(f"Failed to describe image: {str(e)}")

    def save_screenshot(self, image_path: str, output_path: str | None = None) -> str:
        """Save screenshot to specified path.
        
        Args:
            image_path: Source image path
            output_path: Destination path (optional)
            
        Returns:
            Status message
        """
        try:
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image not found: {image_path}")

            if output_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = os.path.join(self.screenshot_dir, f"screenshot_{timestamp}.png")

            # Open and save the image
            img = Image.open(image_path)
            img.save(output_path)

            logger.info("Saved screenshot to: %s", output_path)
            return output_path

        except Exception as e:
            logger.exception("Failed to save screenshot")
            raise ToolExecutionError(f"Failed to save screenshot: {str(e)}")


vision_tool = VisionTool()


# Convenience functions for tool manager
def capture_screen() -> str:
    """Capture full screen."""
    return vision_tool.capture_screen()


def capture_active_window() -> str:
    """Capture active window."""
    return vision_tool.capture_active_window()


def capture_region(x: int, y: int, w: int, h: int) -> str:
    """Capture screen region."""
    return vision_tool.capture_region(x, y, w, h)


def extract_text(image_path: str) -> str:
    """Extract text from image."""
    return vision_tool.extract_text(image_path)


def describe_image(image_path: str) -> str:
    """Describe an image."""
    return vision_tool.describe_image(image_path)


def save_screenshot(image_path: str, output_path: str | None = None) -> str:
    """Save screenshot."""
    return vision_tool.save_screenshot(image_path, output_path)
