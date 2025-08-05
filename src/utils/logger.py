"""
Logger Setup
Configures logging for BOB-Narsum application
"""

import sys
from pathlib import Path
from loguru import logger
from typing import Optional


def setup_logger(log_level: str = "INFO", 
                log_file: Optional[str] = None,
                rotation: str = "1 day",
                retention: str = "30 days",
                format_string: Optional[str] = None) -> None:
    """
    Setup logger configuration for BOB-Narsum
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Path to log file (optional)
        rotation: Log rotation interval
        retention: Log retention period
        format_string: Custom format string (optional)
    """
    
    # Remove default logger
    logger.remove()
    
    # Default format
    if format_string is None:
        format_string = (
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        )
    
    # Console logging
    logger.add(
        sys.stdout,
        format=format_string,
        level=log_level,
        colorize=True
    )
    
    # File logging (if specified)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.add(
            log_file,
            format=format_string,
            level=log_level,
            rotation=rotation,
            retention=retention,
            encoding="utf-8"
        )
        
        logger.info(f"Logging to file: {log_file}")
    
    logger.info(f"Logger configured with level: {log_level}")


def get_logger_config() -> dict:
    """Get current logger configuration"""
    return {
        "handlers": len(logger._core.handlers),
        "level": "INFO",  # Default level since loguru doesn't expose current level easily
        "configured": True
    }
