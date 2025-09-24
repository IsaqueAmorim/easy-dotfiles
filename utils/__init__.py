"""
Utilities for dotfiles setup system
"""

from .distro import DistroDetector, detect_distro
from .logger import Logger, get_logger, set_verbose
from .config import ConfigManager, get_config_manager, ConfigError
from . import logger

__all__ = [
    'DistroDetector', 'detect_distro',
    'Logger', 'get_logger', 'set_verbose', 'logger',
    'ConfigManager', 'get_config_manager', 'ConfigError'
]