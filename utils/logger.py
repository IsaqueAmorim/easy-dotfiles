"""
Colorful logging system using rich
"""

import sys
from datetime import datetime
from enum import Enum
from typing import Optional

from rich.console import Console
from rich.text import Text


class LogLevel(Enum):
    """Log levels enum"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    ERROR = "ERROR"


class Logger:
    """Colorful logger using rich console"""
    
    def __init__(self, verbose: bool = False):
        self.console = Console()
        self.verbose = verbose
        
        # Style configuration for each log level
        self.styles = {
            LogLevel.DEBUG: {
                "icon": "🔍",
                "color": "dim white",
                "prefix_color": "dim"
            },
            LogLevel.INFO: {
                "icon": "ℹ️",
                "color": "blue",
                "prefix_color": "dim blue"
            },
            LogLevel.SUCCESS: {
                "icon": "✅",
                "color": "green",
                "prefix_color": "dim green"
            },
            LogLevel.WARNING: {
                "icon": "⚠️",
                "color": "yellow",
                "prefix_color": "dim yellow"
            },
            LogLevel.ERROR: {
                "icon": "❌",
                "color": "red",
                "prefix_color": "dim red"
            }
        }
    
    def _log(self, level: LogLevel, message: str, show_time: bool = True):
        """Internal logging method"""
        
        # Skip debug messages if not in verbose mode
        if level == LogLevel.DEBUG and not self.verbose:
            return
        
        style_config = self.styles[level]
        
        # Create the log message
        log_text = Text()
        
        # Add timestamp if requested
        if show_time:
            timestamp = datetime.now().strftime("%H:%M:%S")
            log_text.append(f"[{timestamp}] ", style="dim")
        
        # Add icon and level
        log_text.append(f"{style_config['icon']} ", style="bold")
        log_text.append(f"[{level.value}] ", style=style_config['prefix_color'])
        
        # Add the actual message
        log_text.append(message, style=style_config['color'])
        
        # Print to console
        self.console.print(log_text)
    
    def debug(self, message: str, show_time: bool = True):
        """Log debug message"""
        self._log(LogLevel.DEBUG, message, show_time)
    
    def info(self, message: str, show_time: bool = True):
        """Log info message"""
        self._log(LogLevel.INFO, message, show_time)
    
    def success(self, message: str, show_time: bool = True):
        """Log success message"""
        self._log(LogLevel.SUCCESS, message, show_time)
    
    def warning(self, message: str, show_time: bool = True):
        """Log warning message"""
        self._log(LogLevel.WARNING, message, show_time)
    
    def error(self, message: str, show_time: bool = True):
        """Log error message"""
        self._log(LogLevel.ERROR, message, show_time)
    
    def step(self, message: str, step_num: Optional[int] = None, total_steps: Optional[int] = None):
        """Log a step in a process"""
        step_text = Text()
        
        if step_num and total_steps:
            step_text.append(f"[{step_num}/{total_steps}] ", style="bold cyan")
        
        step_text.append("🔄 ", style="bold")
        step_text.append(message, style="bold white")
        
        self.console.print(step_text)
    
    def header(self, title: str, subtitle: Optional[str] = None):
        """Print a section header"""
        self.console.print()
        
        header_text = Text()
        header_text.append("=" * 50, style="cyan")
        self.console.print(header_text)
        
        title_text = Text()
        title_text.append(f" {title.upper()} ", style="bold cyan")
        self.console.print(title_text)
        
        if subtitle:
            subtitle_text = Text()
            subtitle_text.append(f" {subtitle} ", style="dim")
            self.console.print(subtitle_text)
        
        header_text = Text()
        header_text.append("=" * 50, style="cyan")
        self.console.print(header_text)
        self.console.print()
    
    def separator(self, char: str = "-", length: int = 30):
        """Print a separator line"""
        sep_text = Text()
        sep_text.append(char * length, style="dim")
        self.console.print(sep_text)


# Global logger instance
_logger: Optional[Logger] = None


def get_logger(verbose: bool = False) -> Logger:
    """Get global logger instance"""
    global _logger
    if _logger is None:
        _logger = Logger(verbose)
    return _logger


def set_verbose(verbose: bool):
    """Set verbose mode for global logger"""
    global _logger
    if _logger is not None:
        _logger.verbose = verbose
    else:
        # Create logger with verbose mode if it doesn't exist
        _logger = Logger(verbose)


# Convenience functions
def debug(message: str, show_time: bool = True):
    """Log debug message using global logger"""
    get_logger().debug(message, show_time)


def info(message: str, show_time: bool = True):
    """Log info message using global logger"""
    get_logger().info(message, show_time)


def success(message: str, show_time: bool = True):
    """Log success message using global logger"""
    get_logger().success(message, show_time)


def warning(message: str, show_time: bool = True):
    """Log warning message using global logger"""
    get_logger().warning(message, show_time)


def error(message: str, show_time: bool = True):
    """Log error message using global logger"""
    get_logger().error(message, show_time)


def step(message: str, step_num: Optional[int] = None, total_steps: Optional[int] = None):
    """Log a step using global logger"""
    get_logger().step(message, step_num, total_steps)


def header(title: str, subtitle: Optional[str] = None):
    """Print header using global logger"""
    get_logger().header(title, subtitle)


def separator(char: str = "-", length: int = 30):
    """Print separator using global logger"""
    get_logger().separator(char, length)