"""File Manager Tool - Handles file operations across multiple formats."""

import csv
import json
import os
import shutil
import zipfile
from pathlib import Path
from typing import Any

from docx import Document
from PyPDF2 import PdfReader
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from config.exceptions import ToolExecutionError
from config.logging_config import logger


class FileManagerTool:
    """Handles file operations across multiple formats."""

    def __init__(self):
        self.supported_extensions = {
            '.txt': self._read_text, '.md': self._read_markdown,
            '.pdf': self._read_pdf, '.docx': self._read_docx,
            '.json': self._read_json, '.csv': self._read_csv,
            '.html': self._read_html, '.htm': self._read_html
        }
        self.write_handlers = {
            '.txt': self._write_text, '.md': self._write_markdown,
            '.pdf': self._write_pdf, '.docx': self._write_docx,
            '.json': self._write_json, '.csv': self._write_csv
        }

    def read_file(self, file_path: str) -> str:
        """Read and return file contents based on extension.
        
        Args:
            file_path: Path to the file to read
            
        Returns:
            String content of the file
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file type not supported
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = Path(file_path).suffix.lower()
        if ext not in self.supported_extensions:
            raise ValueError(f"Unsupported file type: {ext}")

        try:
            return self.supported_extensions[ext](file_path)
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            raise ToolExecutionError(f"Failed to read file: {str(e)}")

    def write_file(self, file_path: str, content: str) -> bool:
        """Write content to file based on extension.
        
        Args:
            file_path: Path to the file to write
            content: Content to write to the file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)

            ext = Path(file_path).suffix.lower()
            if ext not in self.write_handlers:
                # Default to text file for unknown extensions
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return True

            return self.write_handlers[ext](file_path, content)
        except Exception as e:
            logger.error(f"Error writing file {file_path}: {e}")
            return False

    def _read_text(self, file_path: str) -> str:
        with open(file_path, encoding='utf-8') as f:
            return f.read()

    def _read_markdown(self, file_path: str) -> str:
        with open(file_path, encoding='utf-8') as f:
            return f.read()  # Return raw markdown

    def _read_pdf(self, file_path: str) -> str:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text

    def _read_docx(self, file_path: str) -> str:
        doc = Document(file_path)
        return '\n'.join([paragraph.text for paragraph in doc.paragraphs])

    def _read_json(self, file_path: str) -> str:
        with open(file_path, encoding='utf-8') as f:
            data = json.load(f)
            return json.dumps(data, indent=2)

    def _read_csv(self, file_path: str) -> str:
        with open(file_path, encoding='utf-8') as f:
            reader = csv.reader(f)
            return '\n'.join([','.join(row) for row in reader])

    def _read_html(self, file_path: str) -> str:
        with open(file_path, encoding='utf-8') as f:
            return f.read()

    def _write_text(self, file_path: str, content: str) -> bool:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True

    def _write_markdown(self, file_path: str, content: str) -> bool:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True

    def _write_pdf(self, file_path: str, content: str) -> bool:
        c = canvas.Canvas(file_path, pagesize=letter)
        width, height = letter
        lines = content.split('\n')
        y = height - 40
        for line in lines:
            if y < 40:
                c.showPage()
                y = height - 40
            c.drawString(40, y, line)
            y -= 15
        c.save()
        return True

    def _write_docx(self, file_path: str, content: str) -> bool:
        doc = Document()
        for line in content.split('\n'):
            if line.strip():
                doc.add_paragraph(line)
        doc.save(file_path)
        return True

    def _write_json(self, file_path: str, content: str) -> bool:
        try:
            # Validate JSON first
            json.loads(content)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except json.JSONDecodeError:
            # If not valid JSON, wrap in JSON object
            data = {"content": content}
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            return True

    def _write_csv(self, file_path: str, content: str) -> bool:
        lines = [line.split(',') for line in content.strip().split('\n')]
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(lines)
        return True

    # File operation methods
    def list_directory(self, directory_path: str) -> list[dict[str, Any]]:
        """List contents of a directory.
        
        Args:
            directory_path: Path to directory to list
            
        Returns:
            List of dictionaries with file information
        """
        if not os.path.isdir(directory_path):
            raise FileNotFoundError(f"Directory not found: {directory_path}")

        items = []
        for item in os.listdir(directory_path):
            item_path = os.path.join(directory_path, item)
            stat = os.stat(item_path)
            items.append({
                'name': item,
                'path': item_path,
                'is_directory': os.path.isdir(item_path),
                'size': stat.st_size,
                'modified': stat.st_mtime
            })
        return sorted(items, key=lambda x: (not x['is_directory'], x['name'].lower()))

    def create_directory(self, dir_path: str) -> bool:
        """Create a directory.
        
        Args:
            dir_path: Path of directory to create
            
        Returns:
            True if successful
        """
        try:
            os.makedirs(dir_path, exist_ok=True)
            return True
        except Exception as e:
            logger.error(f"Error creating directory {dir_path}: {e}")
            return False

    def delete_file(self, file_path: str) -> bool:
        """Delete a file.
        
        Args:
            file_path: Path to file to delete
            
        Returns:
            True if successful
        """
        try:
            if os.path.isfile(file_path):
                os.remove(file_path)
                return True
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting {file_path}: {e}")
            return False

    def copy_file(self, src: str, dst: str) -> bool:
        """Copy a file or directory.
        
        Args:
            src: Source path
            dst: Destination path
            
        Returns:
            True if successful
        """
        try:
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
            return True
        except Exception as e:
            logger.error(f"Error copying from {src} to {dst}: {e}")
            return False

    def move_file(self, src: str, dst: str) -> bool:
        """Move a file or directory.
        
        Args:
            src: Source path
            dst: Destination path
            
        Returns:
            True if successful
        """
        try:
            shutil.move(src, dst)
            return True
        except Exception as e:
            logger.error(f"Error moving from {src} to {dst}: {e}")
            return False

    def create_zip(self, source_path: str, zip_path: str) -> bool:
        """Create a ZIP archive.
        
        Args:
            source_path: Path to file or directory to compress
            zip_path: Path for the output ZIP file
            
        Returns:
            True if successful
        """
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                if os.path.isdir(source_path):
                    for root, dirs, files in os.walk(source_path):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path,
                                                    os.path.dirname(source_path))
                            zipf.write(file_path, arcname)
                else:
                    zipf.write(source_path, os.path.basename(source_path))
            return True
        except Exception as e:
            logger.error(f"Error creating ZIP {zip_path}: {e}")
            return False

    def extract_zip(self, zip_path: str, extract_to: str) -> bool:
        """Extract a ZIP archive.
        
        Args:
            zip_path: Path to ZIP file
            extract_to: Directory to extract contents to
            
        Returns:
            True if successful
        """
        try:
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                zipf.extractall(extract_to)
            return True
        except Exception as e:
            logger.error(f"Error extracting ZIP {zip_path}: {e}")
            return False

# Singleton instance
file_manager_tool = FileManagerTool()

# Convenience functions for tool manager
def read_file(file_path: str) -> str:
    """Read file content."""
    return file_manager_tool.read_file(file_path)

def write_file(file_path: str, content: str) -> str:
    """Write content to file."""
    success = file_manager_tool.write_file(file_path, content)
    if success:
        return f"Successfully wrote to {file_path}"
    else:
        raise ToolExecutionError(f"Failed to write to {file_path}")

def list_directory(directory_path: str) -> str:
    """List directory contents."""
    items = file_manager_tool.list_directory(directory_path)
    if not items:
        return f"Directory {directory_path} is empty"

    result = [f"Contents of {directory_path}:"]
    for item in items:
        icon = "📁" if item['is_directory'] else "📄"
        size_str = f" ({item['size']} bytes)" if not item['is_directory'] else ""
        result.append(f"{icon} {item['name']}{size_str}")
    return '\n'.join(result)

def create_directory(dir_path: str) -> str:
    """Create a directory."""
    if file_manager_tool.create_directory(dir_path):
        return f"Created directory: {dir_path}"
    else:
        raise ToolExecutionError(f"Failed to create directory: {dir_path}")

def delete_file(file_path: str) -> str:
    """Delete a file or directory."""
    if file_manager_tool.delete_file(file_path):
        return f"Deleted: {file_path}"
    else:
        raise ToolExecutionError(f"Failed to delete: {file_path}")

def copy_file(src: str, dst: str) -> str:
    """Copy a file or directory."""
    if file_manager_tool.copy_file(src, dst):
        return f"Copied from {src} to {dst}"
    else:
        raise ToolExecutionError(f"Failed to copy from {src} to {dst}")

def move_file(src: str, dst: str) -> str:
    """Move a file or directory."""
    if file_manager_tool.move_file(src, dst):
        return f"Moved from {src} to {dst}"
    else:
        raise ToolExecutionError(f"Failed to move from {src} to {dst}")

def create_zip(source_path: str, zip_path: str) -> str:
    """Create a ZIP archive."""
    if file_manager_tool.create_zip(source_path, zip_path):
        return f"Created ZIP archive: {zip_path}"
    else:
        raise ToolExecutionError(f"Failed to create ZIP: {zip_path}")

def extract_zip(zip_path: str, extract_to: str) -> str:
    """Extract a ZIP archive."""
    if file_manager_tool.extract_zip(zip_path, extract_to):
        return f"Extracted {zip_path} to {extract_to}"
    else:
        raise ToolExecutionError(f"Failed to extract ZIP: {zip_path}")
