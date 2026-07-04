"""Logging configuration for Roohu AI."""

import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logging(log_file: str = "logs/roohu.log", level: int = logging.INFO) -> logging.Logger:
    """Set up application logging with file and console handlers.

    Args:
        log_file: Path to log file.
        level: Logging level.

    Returns:
        Configured logger instance.
    """
    """Set up application logging with file and console handlers.

    Args:
        log_file: Path to log file.
        level: Logging level.

    Returns:
        Configured logger instance.
    """
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = RotatingFileHandler(
        log_file, maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)

    logger = logging.getLogger("roohu")
    logger.setLevel(level)
    logger.handlers.clear()
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.propagate = False

    return logger


logger = setup_logging()
